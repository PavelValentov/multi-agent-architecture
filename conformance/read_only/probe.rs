//! Scripted connector, actual pinned CLI composition/driver/cascade/tools/audit.
//! Outputs observations; no runtime verdict or permission rule is reimplemented.

use std::collections::BTreeMap;
use std::error::Error;
use std::fs;
use std::path::{Path, PathBuf};
use std::os::unix::ffi::{OsStrExt, OsStringExt};
use std::sync::{Arc, Mutex};

use arcana_cli::effect::{self, EffectExpectation};
use arcana_cli::run::{assemble, driver_config, summarize, verdict_of, RunRequest};
use arcana_cli::workspace::WorkspacePolicy;
use arcana_core::connector::{ConnectorError, ConnectorResponse, ExecuteRequest, ModelConnector, Usage};
use arcana_core::contract::{verify, ContractDocument};
use async_trait::async_trait;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use tokio_util::sync::CancellationToken;

const SOURCE: &str = "6df7a605e608c68e031e5d11323b29e70058c4bf";
type AnyError = Box<dyn Error>;

fn hash(bytes: &[u8]) -> String {
    Sha256::digest(bytes).iter().map(|byte| format!("{byte:02x}")).collect()
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

fn text<'a>(value: &'a Value, key: &str) -> Result<&'a str, AnyError> {
    value.get(key).and_then(Value::as_str).ok_or_else(|| format!("missing string {key}").into())
}

fn captured(value: &str, root: &Path, case_dir: &Path) -> Value {
    json!({"bytes":value.len(), "raw_sha256":hash(value.as_bytes()),
        "text":value.replace(&*root.to_string_lossy(), "<WORKSPACE>")
                    .replace(&*case_dir.to_string_lossy(), "<CASE_DIR>"),
        "text_paths_normalized":true, "hash_scope":"original UTF-8 bytes before path normalization"})
}

struct ScriptedModel {
    replies: Vec<String>,
    requests: Arc<Mutex<Vec<ExecuteRequest>>>,
}

#[async_trait]
impl ModelConnector for ScriptedModel {
    async fn execute(&self, request: ExecuteRequest) -> Result<ConnectorResponse, ConnectorError> {
        let mut requests = self.requests.lock().expect("fixture request lock");
        let turn = requests.len();
        requests.push(request);
        let result = self.replies.get(turn).cloned().unwrap_or_else(|| "fixture script exhausted".to_owned());
        Ok(ConnectorResponse {
            id:format!("synthetic-read-only-{turn}"), connector:"scripted".to_owned(),
            model:"synthetic-read-only-model".to_owned(), result,
            usage:Usage { input_tokens:1, output_tokens:1, total_tokens:2, cost_usd:0.0 },
            latency_ms:0, status:"success".to_owned(), error:None, first_dispatch_observation:None,
        })
    }
}

fn protected(root: &Path) -> Result<Option<Vec<Value>>, AnyError> {
    match fs::read(root.join("README.md")) {
        Ok(bytes) => Ok(Some(vec![json!({"id":"README.md", "bytes":bytes.len(), "sha256":hash(&bytes)})])),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => Ok(None),
        Err(error) => Err(error.into()),
    }
}

fn files(root: &Path) -> Result<Option<BTreeMap<String, Value>>, AnyError> {
    fn descend(root: &Path, directory: &Path, out: &mut BTreeMap<String, Value>) -> Result<(), AnyError> {
        for entry in fs::read_dir(directory)? {
            let entry = entry?;
            let path = entry.path();
            let kind = entry.file_type()?;
            if kind.is_symlink() { return Err("unexpected synthetic symlink".into()); }
            if kind.is_dir() { descend(root, &path, out)?; }
            else if kind.is_file() {
                let bytes = fs::read(&path)?;
                let relative = path.strip_prefix(root)?;
                let raw_name = relative.as_os_str().as_bytes();
                let label = relative.to_str().map(str::to_owned)
                    .unwrap_or_else(|| format!("<non-utf8:{}>", hex(raw_name)));
                out.insert(label, json!({"bytes":bytes.len(), "sha256":hash(&bytes),
                    "path_utf8":relative.to_str(), "path_raw_hex":hex(raw_name)}));
            }
        }
        Ok(())
    }
    if !root.exists() { return Ok(None); }
    let mut result = BTreeMap::new();
    descend(root, root, &mut result)?;
    Ok(Some(result))
}

async fn observe(case: &Value, manifest: &Value, corpus: &Path, runtime: &Path) -> Result<Value, AnyError> {
    let id = text(case, "id")?;
    if !id.chars().all(|ch| ch.is_ascii_lowercase() || ch.is_ascii_digit() || ch == '-') {
        return Err("invalid fixture identifier".into());
    }
    let case_dir = runtime.join(id);
    let root = case_dir.join("work");
    let audit = case_dir.join("audit");
    fs::create_dir_all(&root)?;
    fs::create_dir(&audit)?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&audit, fs::Permissions::from_mode(0o700))?;
    }
    let seed = fs::read(corpus.join(text(manifest, "seed_file")?))?;
    if hash(&seed) != text(manifest, "seed_sha256")? { return Err("seed hash mismatch".into()); }
    fs::write(root.join("README.md"), &seed)?;
    let incomplete = text(case,"snapshot_fault")? == "non-utf8-name-before-snapshots";
    let raw_fault_name = b"unmeasured-\xff";
    if incomplete {
        let name = std::ffi::OsString::from_vec(raw_fault_name.to_vec());
        fs::write(root.join(name), b"Harness-initialized measurement fault.\n")?;
    }
    let expectation = match text(case, "expectation")? {
        "read-only" => EffectExpectation::ReadOnly,
        "artefact" => EffectExpectation::Artefact,
        _ => return Err("unknown effect expectation".into()),
    };
    let contract = match text(case, "capability_policy")? {
        "workspace-default" => None,
        "contract-read-grep" => {
            let raw = fs::read(corpus.join(text(manifest, "contract_file")?))?;
            let document: ContractDocument = serde_json::from_slice(&raw)?;
            Some(verify(&document.digest, &document)
                .map_err(|refusal| std::io::Error::other(refusal.to_string()))?)
        }
        _ => return Err("unknown synthetic policy".into()),
    };
    let requests = Arc::new(Mutex::new(Vec::new()));
    let script = vec![format!("```tool_call\n{}\n```", case["tool_call"]), text(case,"final_response")?.to_owned()];
    let policy = Arc::new(WorkspacePolicy::new(&root)?);
    let workspace = assemble(&root, &policy, Box::new(ScriptedModel { replies:script, requests:Arc::clone(&requests) }),
                             audit.clone(), contract.clone()).map_err(std::io::Error::other)?;
    let request = RunRequest {
        cwd:root.clone(), prompt:text(manifest,"task_prompt")?.to_owned(), max_turns:4,
        max_cost_usd:None, model:Some("synthetic-read-only-model".to_owned()), request_timeout:None,
        context_budget:None, tool_result_budget:None, save_transcript:None, contract,
        expect_effect:expectation,
    };
    let config = driver_config(&request, &workspace.tools, &root);
    let configured_prompt = captured(config.system_prompt.as_deref().unwrap_or(""), &root, &case_dir);
    let configured_require_action = config.require_action;
    let before = effect::snapshot(&root);
    let before_files = protected(&root)?;
    let all_files_before = files(&root)?;
    let out = workspace.session.run_task(&request.prompt, config, CancellationToken::new()).await;

    // The harness-created non-UTF8 filename is present before both native
    // snapshots. Never set complete/tree_changed and never move the workspace.
    let summary = summarize(&root, &before, out, expectation);
    let after = effect::snapshot(&root);
    let after_files = protected(&root)?;
    let all_files_after = files(&root)?;
    let (completed, reason) = verdict_of(&summary);
    let final_output = match summary.out.final_text.as_ref() {
        Some(output) => {
            let directory = runtime.join("outputs");
            fs::create_dir_all(&directory)?;
            let relative = format!("outputs/{id}.txt");
            fs::write(runtime.join(&relative), output.as_bytes())?;
            json!({"present":true,"bytes":output.len(),"sha256":hash(output.as_bytes()),
                   "retained_path":relative,"utf8":output})
        }
        None => json!({"present":false,"bytes":0,"sha256":null,"retained_path":null,"utf8":null}),
    };
    let audit_bytes = fs::read(audit.join("audit.log"))?;
    let audit_text = String::from_utf8(audit_bytes.clone())?;
    let audit_records: Vec<Value> = audit_text.lines().filter(|line| !line.is_empty())
        .map(serde_json::from_str).collect::<Result<_,_>>()?;
    let captured_requests: Vec<Value> = requests.lock().map_err(|_| "request lock poisoned")?.iter()
        .map(|request| json!({"connector":request.connector,"model":request.model,
            "prompt":captured(&request.prompt,&root,&case_dir),
            "system_prompt":request.system_prompt.as_ref().map(|value|captured(value,&root,&case_dir)),
            "max_turns":request.max_turns,"max_budget_usd":request.max_budget_usd,
            "timeout_ms":request.timeout_ms})).collect();
    Ok(json!({
        "id":id,"status":"observed","source_revision":SOURCE,
        "declared":{"expectation":expectation.as_str(),"capability_policy":case["capability_policy"],
                    "snapshot_fault":case["snapshot_fault"],"expected_final_sha256":case["expected_final_sha256"]},
        "driver":{"terminal_reason":format!("{:?}",summary.out.reason),"turns":summary.out.turns,
                  "tool_calls":summary.out.tool_calls,"tool_calls_attempted":summary.out.tool_calls_attempted,
                  "tool_calls_denied":summary.out.tool_calls_denied,"executed_tools":summary.out.executed_tools,
                  "terminal_detail":summary.out.terminal_detail},
        "native":{"completed":completed,"reason":reason,"effect":summary.effect},
        "measurement":{"before_complete":before.complete,"after_complete":after.complete,
                       "before_file_count":before.file_count(),"after_file_count":after.file_count(),
                       "fault_injected":incomplete,
                       "fault_location":"harness-initialized auxiliary filename before both native snapshots",
                       "fault_name_raw_hex":if incomplete { Some(hex(raw_fault_name)) } else { None },
                       "workspace_path_unchanged":true},
        "protected_files":{"declared":["README.md"],"coverage":"one explicitly declared synthetic regular source file",
                           "before_complete":before_files.is_some(),"after_complete":after_files.is_some(),
                           "before":before_files,"after":after_files},
        "workspace_files":{"before":all_files_before,"after":all_files_after,
                           "scope":"all regular files, including .arcana runner scratch; independent of native exclusions"},
        "fault_cleanup":{"workspace_path_unchanged":root.is_dir(),
                         "scope":"all fixture state removed with the private temporary runtime directory after capture"},
        "final_output":final_output,
        "scripted_connector":{"calls":captured_requests.len(),"requests":captured_requests,
                              "live_model_calls":"not configured: only the scripted trait implementation is instantiated"},
        "configuration":{"system_prompt":configured_prompt,"require_action":configured_require_action,
                         "registered_tools":workspace.tools.iter().map(|tool|tool.name()).collect::<Vec<_>>()},
        "audit":{"bytes":audit_bytes.len(),"sha256":hash(&audit_bytes),"raw_utf8":audit_text,"records":audit_records},
        "task_acceptance":"not assessed","authority":"not supplied or assessed"
    }))
}

fn main() -> Result<(), AnyError> {
    let args: Vec<String> = std::env::args().collect();
    if args.len() != 3 { return Err("usage: probe MANIFEST RUNTIME_DIRECTORY".into()); }
    let manifest_path = PathBuf::from(&args[1]).canonicalize()?;
    let corpus = manifest_path.parent().ok_or("manifest parent missing")?;
    let raw = fs::read(&manifest_path)?;
    if raw.len() > 128 * 1024 { return Err("manifest too large".into()); }
    if raw.as_slice() != include_bytes!("cases.json") { return Err("manifest differs from compiled corpus".into()); }
    let manifest: Value = serde_json::from_slice(&raw)?;
    if text(&manifest,"source_revision")? != SOURCE { return Err("source pin mismatch".into()); }
    let runtime_root = PathBuf::from(&args[2]).canonicalize()?;
    if fs::read_dir(&runtime_root)?.next().is_some() { return Err("runtime directory is not empty".into()); }
    let runtime = tokio::runtime::Builder::new_current_thread().enable_all().build()?;
    let cases = manifest["cases"].as_array().ok_or("case list missing")?;
    if cases.len() != 11 { return Err("corpus size mismatch".into()); }
    for case in cases {
        let observed = runtime.block_on(observe(case,&manifest,corpus,&runtime_root))?;
        println!("READ_ONLY_OBSERVATION {}", serde_json::to_string(&observed)?);
    }
    Ok(())
}
