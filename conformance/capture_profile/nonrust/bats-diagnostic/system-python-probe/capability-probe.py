import fcntl,hashlib,json,os,sys
names=("F_ADD_SEALS","F_GET_SEALS","F_SEAL_SEAL","F_SEAL_SHRINK","F_SEAL_GROW","F_SEAL_WRITE")
x={"version":sys.version,"executable":sys.executable,"fcntl_file":getattr(fcntl,"__file__",None),"constants":{k:getattr(fcntl,k,None) for k in names},"memfd_create":hasattr(os,"memfd_create"),"mfd_allow_sealing":getattr(os,"MFD_ALLOW_SEALING",None)}
if x["fcntl_file"]: x["fcntl_sha256"]=hashlib.sha256(open(x["fcntl_file"],"rb").read()).hexdigest()
if all(hasattr(fcntl,k) for k in names) and x["memfd_create"]:
 try:
  fd=os.memfd_create("nonsecret-capability-probe",os.MFD_ALLOW_SEALING); os.write(fd,b"fixture"); seals=fcntl.F_SEAL_SEAL|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_GROW|fcntl.F_SEAL_WRITE; fcntl.fcntl(fd,fcntl.F_ADD_SEALS,seals); observed=fcntl.fcntl(fd,fcntl.F_GET_SEALS); x["seal_probe"]={"requested":seals,"observed":observed,"equal":seals==observed}; os.close(fd)
 except OSError as e: x["seal_probe"]={"error":repr(e),"errno":e.errno}
else: x["seal_probe"]={"skipped":"Missing interpreter API"}
print(json.dumps(x))
