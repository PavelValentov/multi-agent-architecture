//! Observe the actual pinned arcana-core contract reader on raw JSON bytes.
//!
//! Compile against the full upstream core library and its matching serde_json
//! build. The build record must establish the source revision and features;
//! the revision label below cannot authenticate an arbitrary linked library.
//! No verifier, canonicalizer, authority provider, or model is implemented here.
//!
//! Usage: probe --expected-digest DIGEST [--emit-synthetic-values] < fixture.json
//! Exit 0: a native outcome was observed, including a native refusal.
//! Exit 2: the probe refused its invocation or bounded input.
//! Exit 3: the structured observation could not be written.
//!
//! Values are redacted by default. Only pass --emit-synthetic-values for public
//! synthetic fixtures: it opts into disclosing projection, tools and metadata.
//! Parser/verifier error messages are never emitted, because they may contain
//! document content. The input/output limits are probe limits, not native ones.

#![forbid(unsafe_code)]

use std::env;
use std::io::{self, Read, Write};
use std::process::ExitCode;

use arcana_core::contract::{digest_of, is_wellformed_digest, verify, ContractDocument};
use serde_json::{json, Value};

const READER_REVISION: &str = "6df7a605e608c68e031e5d11323b29e70058c4bf";
const MAX_DOCUMENT_BYTES: usize = 1024 * 1024;
const MAX_EMITTED_VALUE_BYTES: usize = 64 * 1024;
const MAX_ARGUMENT_BYTES: usize = 256;

struct Invocation {
    expected_digest: String,
    emit_synthetic_values: bool,
}

fn invocation() -> Result<Invocation, ()> {
    let mut args = env::args_os().skip(1);
    let mut expected_digest = None;
    let mut emit_synthetic_values = false;
    while let Some(argument) = args.next() {
        match argument.to_str() {
            Some("--expected-digest") if expected_digest.is_none() => {
                let value = args.next().ok_or(())?;
                let value = value.to_str().ok_or(())?;
                if value.len() > MAX_ARGUMENT_BYTES {
                    return Err(());
                }
                expected_digest = Some(value.to_owned());
            }
            Some("--emit-synthetic-values") if !emit_synthetic_values => {
                emit_synthetic_values = true;
            }
            _ => return Err(()),
        }
    }
    Ok(Invocation {
        expected_digest: expected_digest.ok_or(())?,
        emit_synthetic_values,
    })
}

fn report() -> Value {
    json!({
        "probe": "native-reader-characterization-v1",
        "scope": "arcana-core-contract",
        "reader_revision": READER_REVISION,
        "status": "refused",
        "phase": "invocation",
        "probe_error": null,
        "expected_digest": null,
        "synthetic_values_requested": false,
        "limits": {
            "document_bytes": MAX_DOCUMENT_BYTES,
            "emitted_value_bytes": MAX_EMITTED_VALUE_BYTES
        },
        "input": {"bytes": null, "sha256": null},
        "deserialization": {"status": "not_reached"},
        "verification": {"status": "not_reached", "code": null},
        "source_digest_match": null,
        "preimage": null,
        "allowlist_source": null,
        "effective_allowlist": null,
        "allowlist_observation": null,
        "projection": null,
        "projection_observation": null,
        "accessors": null,
        "profile_compatibility": "not_assessed",
        "task_readiness": "not_assessed",
        "execution_authority": "not_assessed",
        "live_effects_performed": false
    })
}

fn wrapper_refusal(mut report: Value, phase: &str, code: &str) -> (Value, u8) {
    report["status"] = json!("refused");
    report["phase"] = json!(phase);
    report["probe_error"] = json!(code);
    (report, 2)
}

fn text_observation(value: Option<&str>, disclose: bool) -> Value {
    match value {
        None => json!({"present": false, "utf8_bytes": 0, "sha256": null, "value": null}),
        Some(value) => json!({
            "present": true,
            "utf8_bytes": value.len(),
            "sha256": digest_of(value.as_bytes()),
            "value": if disclose && value.len() <= MAX_EMITTED_VALUE_BYTES {
                Some(value)
            } else {
                None
            }
        }),
    }
}

fn observe() -> (Value, u8) {
    let mut report = report();
    let invocation = match invocation() {
        Ok(invocation) => invocation,
        Err(()) => return wrapper_refusal(report, "invocation", "INVOCATION_ERROR"),
    };
    let expected = invocation.expected_digest.as_str();
    let disclose = invocation.emit_synthetic_values;
    report["synthetic_values_requested"] = json!(disclose);
    // A malformed argument still reaches the native verifier after parsing,
    // but is never echoed into this report.
    if is_wellformed_digest(expected) {
        report["expected_digest"] = json!(expected);
    }

    let mut raw = Vec::new();
    let read = io::stdin()
        .lock()
        .take((MAX_DOCUMENT_BYTES + 1) as u64)
        .read_to_end(&mut raw);
    if read.is_err() {
        return wrapper_refusal(report, "input", "INPUT_UNREADABLE");
    }
    report["input"]["bytes"] = json!(raw.len());
    if raw.len() > MAX_DOCUMENT_BYTES {
        // This is only the bounded prefix; do not label its hash as the input's.
        return wrapper_refusal(report, "input", "DOCUMENT_SIZE_LIMIT");
    }
    report["input"]["sha256"] = json!(digest_of(&raw));

    let document: ContractDocument = match serde_json::from_slice(&raw) {
        Ok(document) => document,
        Err(error) => {
            let category = match error.classify() {
                serde_json::error::Category::Io => "io",
                serde_json::error::Category::Syntax => "syntax",
                serde_json::error::Category::Data => "data",
                serde_json::error::Category::Eof => "eof",
            };
            report["status"] = json!("observed");
            report["phase"] = json!("deserialization");
            report["deserialization"] = json!({
                "status": "refused",
                "category": category,
                "line": error.line(),
                "column": error.column()
            });
            return (report, 0);
        }
    };
    report["deserialization"]["status"] = json!("accepted");
    report["source_digest_match"] = json!(document.digest == expected);
    report["status"] = json!("observed");
    report["phase"] = json!("verification");

    let binding = match verify(expected, &document) {
        Ok(binding) => binding,
        Err(error) => {
            report["verification"] = json!({"status": "refused", "code": error.code()});
            return (report, 0);
        }
    };
    report["verification"]["status"] = json!("verified");
    report["preimage"] = json!(binding.preimage().as_str());
    report["allowlist_source"] = json!(binding.allowlist_source().as_str());

    // Hash the actual accessor's sorted set encoding, without inventing an
    // enforcement policy or exposing unknown tool names by default.
    let allowlist = match serde_json::to_vec(binding.allowlist()) {
        Ok(bytes) => bytes,
        Err(_) => return wrapper_refusal(report, "observation", "OBSERVATION_ENCODING_ERROR"),
    };
    let emit_allowlist = disclose && allowlist.len() <= MAX_EMITTED_VALUE_BYTES;
    report["allowlist_observation"] = json!({
        "count": binding.allowlist().len(),
        "encoding": "serde_json-compact-sorted-string-array",
        "bytes": allowlist.len(),
        "sha256": digest_of(&allowlist),
        "values_emitted": emit_allowlist
    });
    if emit_allowlist {
        report["effective_allowlist"] = json!(binding.allowlist());
    }

    let projection = binding.projection();
    let emit_projection = disclose && projection.len() <= MAX_EMITTED_VALUE_BYTES;
    report["projection_observation"] = json!({
        "utf8_bytes": projection.len(),
        "sha256": digest_of(projection.as_bytes()),
        "value_emitted": emit_projection
    });
    if emit_projection {
        report["projection"] = json!(projection);
    }
    report["accessors"] = json!({
        "digest": binding.digest(),
        "kc2_revision": text_observation(binding.kc2_revision(), disclose),
        "kc2_snapshot": text_observation(binding.kc2_snapshot(), disclose)
    });
    (report, 0)
}

fn main() -> ExitCode {
    let (report, code) = observe();
    let stdout = io::stdout();
    let mut output = io::BufWriter::new(stdout.lock());
    if serde_json::to_writer(&mut output, &report).is_err()
        || output.write_all(b"\n").is_err()
        || output.flush().is_err()
    {
        return ExitCode::from(3);
    }
    ExitCode::from(code)
}
