#!/usr/bin/env python3
"""KAI Acceptance 2027 draft validator: local structure and registry binding only."""
import argparse, hashlib, json, re, sys
from pathlib import Path
DOMAINS={"architecture_ssot","implementation_code","build_supply_chain","ci_test_quality","security_privacy","interfaces_contracts","performance_resources","platform_hardware","blockchain_protocol","ai_data_models","operations_recovery","governance_release_docs"}
GATES=tuple("G%d"%i for i in range(10))
APPLICABILITY={"MANDATORY","CONDITIONAL","REFERENCE","NOT_APPLICABLE"}
DELIVERY={"PROPOSED","MAPPED","IMPLEMENTED","RESIDUAL","BLOCKED","UNRESOLVED","EXCLUDED"}
VERIFICATION={"PLANNED","TESTED","CI_VERIFIED","E2E_VERIFIED","VERIFIED"}
SHA40=re.compile(r"^[a-f0-9]{40}$"); SHA64=re.compile(r"^[a-f0-9]{64}$")
def field(line,key):
 m=re.search(r"(?:^|[, {])"+re.escape(key)+r":\s*([^,}]+)",line)
 if not m:return None
 v=m.group(1).strip().strip("'").strip('"')
 if v=="true":return True
 if v=="false":return False
 if v=="null":return None
 return v
def load_registry(path):
 text=path.read_text(encoding="utf-8")
 if not re.search(r"^repositories:\s*$",text,re.M):raise ValueError("repositories section missing")
 result={}; active=False
 for line in text.splitlines():
  if re.match(r"^repositories:\s*$",line):active=True;continue
  if active and line and not line.startswith(" "):break
  if active and re.match(r"^\s+- \{name:",line):
   n=field(line,"name")
   if not n or n in result:raise ValueError("missing or duplicate repository name: "+str(n))
   result[n]={"repository_id":field(line,"id"),"tier":field(line,"tier"),"profile":field(line,"profile"),"domain":field(line,"domain"),"layer":field(line,"layer"),"criticality":field(line,"criticality"),"security_class":field(line,"security_class"),"maturity_class":field(line,"maturity_class"),"canonical":field(line,"canonical"),"registry_exempt":field(line,"exempt"),"registry_status":field(line,"status"),"migrated_to":field(line,"migrated_to")}
 if not result:raise ValueError("no repository rows parsed")
 return result
def validate_run_ref(ref,repo):
 errors=[]; required=("repository","workflow","workflow_id","run_id","run_attempt","tested_sha","source_commit_sha","source_tree_sha")
 for k in required:
  if k not in ref:errors.append("evidence reference missing "+k)
 if ref.get("repository")!="A-TownChain-Okosystems/"+repo:errors.append("evidence repository mismatch")
 for k in ("workflow_id","run_id","run_attempt"):
  if k in ref and (not isinstance(ref[k],int) or ref[k]<=0):errors.append(k+" must be positive integer")
 for k in ("tested_sha","source_commit_sha","source_tree_sha"):
  if k in ref and (not isinstance(ref[k],str) or not SHA40.fullmatch(ref[k])):errors.append(k+" must be full 40-hex SHA")
 if ref.get("tested_sha") and ref.get("source_commit_sha") and ref["tested_sha"]!=ref["source_commit_sha"]:errors.append("source_commit_sha must equal tested_sha (PR #149)")
 return errors
def validate_profile(p,entry,filename="<memory>",expected_registry_sha=None):
 e=[]; required=("profile_version","profile_key","repository","source_registry","registry_blob_sha","registry_metadata","applicability","applicability_reason","domain_profiles","delivery_status","verification_level","gates","acceptance_basis","findings","verification_attestation")
 for k in required:
  if k not in p:e.append(filename+": missing "+k)
 if e:return e
 name=p["repository"]
 if p["profile_key"]!=name:e.append(filename+": profile_key mismatch")
 if p["source_registry"]!="registry/repositories.yaml":e.append(filename+": invalid source_registry")
 if not isinstance(p["registry_blob_sha"],str) or not SHA40.fullmatch(p["registry_blob_sha"]):e.append(filename+": registry_blob_sha must be 40-hex")
 if p["acceptance_basis"]!="SCR-0127 (PROPOSED; owner decision pending)":e.append(filename+": SCR-0127 pending state must be preserved")
 if expected_registry_sha and p["registry_blob_sha"]!=expected_registry_sha:e.append(filename+": registry_blob_sha does not bind the exact registry blob")
 if (p["registry_metadata"].get("registry_exempt") or not p["registry_metadata"].get("canonical")) and p["applicability"]=="MANDATORY":e.append(filename+": non-canonical or exempt repository cannot be silently marked MANDATORY")
 if p["applicability"] not in APPLICABILITY:e.append(filename+": invalid applicability")
 if not isinstance(p["applicability_reason"],str) or not p["applicability_reason"].strip():e.append(filename+": applicability_reason required")
 if p["delivery_status"] not in DELIVERY:e.append(filename+": invalid delivery_status")
 if p["verification_level"] not in VERIFICATION:e.append(filename+": invalid verification_level")
 ds=p["domain_profiles"]
 if not isinstance(ds,list) or not ds or len(ds)!=len(set(ds)):e.append(filename+": domain_profiles must be non-empty and unique")
 elif any(d not in DOMAINS for d in ds):e.append(filename+": unknown domain profile")
 for k,v in entry.items():
  if p["registry_metadata"].get(k)!=v:e.append(filename+": registry metadata mismatch: "+k)
 gs=p["gates"]
 if not isinstance(gs,dict) or set(gs)!=set(GATES):e.append(filename+": gates must define exactly G0-G9");gs={}
 for gid,g in gs.items():
  if not isinstance(g,dict) or g.get("state") not in {"PENDING","PASS","FAIL","BLOCKED","NOT_APPLICABLE"}:e.append(filename+": invalid gate state "+gid);continue
  refs=g.get("evidence_refs")
  if not isinstance(refs,list):e.append(filename+": evidence_refs must be array "+gid);continue
  for r in refs:
   if not isinstance(r,dict):e.append(filename+": evidence ref must be object "+gid)
   else:e.extend(filename+": "+gid+": "+x for x in validate_run_ref(r,name))
  if g["state"]=="PASS" and not refs:e.append(filename+": "+gid+" PASS requires exact run evidence")
  if g["state"]=="NOT_APPLICABLE" and not (isinstance(g.get("not_applicable_reason"),str) and g["not_applicable_reason"].strip()):e.append(filename+": "+gid+" NOT_APPLICABLE requires not_applicable_reason")
 a=p["verification_attestation"]
 if p["verification_level"]=="VERIFIED":
  if not isinstance(a,dict):e.append(filename+": VERIFIED requires verification_attestation")
  else:
   if not a.get("attestation_ref"):e.append(filename+": attestation_ref required")
   if not isinstance(a.get("sha256"),str) or not SHA64.fullmatch(a["sha256"]):e.append(filename+": attestation SHA-256 invalid")
   if not isinstance(a.get("verifier_run"),dict):e.append(filename+": verifier_run required")
   else:e.extend(filename+": attestation: "+x for x in validate_run_ref(a["verifier_run"],name))
  for gid,g in gs.items():
   if isinstance(g,dict) and g.get("state") not in {"PASS","NOT_APPLICABLE"}:e.append(filename+": VERIFIED requires all gates PASS or N/A")
 return e
def validate_tree(root):
 regpath=root/"registry"/"repositories.yaml"; reg=load_registry(regpath); raw=regpath.read_bytes(); regsha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest(); pdir=root/"acceptance"/"2027"/"repository-profiles"; ddir=root/"acceptance"/"2027"/"domains"
 errors=[]; files=sorted(pdir.glob("*.json")); seen={}
 for f in files:
  try:p=json.loads(f.read_text(encoding="utf-8"))
  except Exception as x:errors.append(str(f)+": invalid JSON: "+str(x));continue
  n=p.get("repository")
  if not isinstance(n,str):errors.append(str(f)+": repository missing");continue
  if n in seen:errors.append("duplicate profile: "+n);continue
  seen[n]=f
  if n not in reg:errors.append("profile absent from registry: "+n);continue
  errors.extend(validate_profile(p,reg[n],str(f.relative_to(root)),regsha))
 if set(reg)!=set(seen):errors.append("profile inventory mismatch; missing="+str(sorted(set(reg)-set(seen)))+" extra="+str(sorted(set(seen)-set(reg))))
 domains=sorted(ddir.glob("*.json"))
 if {f.stem for f in domains}!=DOMAINS:errors.append("domain profile set must contain exactly 12 declared domains")
 for f in domains:
  try:
   d=json.loads(f.read_text(encoding="utf-8"))
   if d.get("domain_id")!=f.stem or d.get("status")!="DRAFT" or d.get("normative") is not False:errors.append(str(f)+": domain must remain explicitly DRAFT/non-normative")
  except Exception as x:errors.append(str(f)+": invalid JSON: "+str(x))
 try:
  s=json.loads((root/"schemas"/"kai-acceptance-profile.schema.json").read_text(encoding="utf-8"))
  if s.get("$schema")!="https://json-schema.org/draft/2020-12/schema":errors.append("schema must declare JSON Schema 2020-12")
 except Exception as x:errors.append("schema invalid: "+str(x))
 return errors,len(reg),len(files),len(domains)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2]);args=ap.parse_args()
 errors,n,p,d=validate_tree(args.root);print("KAI Acceptance 2027: %d/%d repository profiles; %d/12 domain profiles"%(p,n,d));print("Scope: structural + registry binding only; no GitHub API or artifact verification.")
 for x in errors:print("FAIL: "+x)
 if errors:return 1
 print("PASS: profile inventory, registry binding, domain set and local invariants.");return 0
if __name__=="__main__":sys.exit(main())
