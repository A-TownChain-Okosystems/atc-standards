import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"tools"/"kai-acceptance"))
import validate_profiles as v
ENTRY={"repository_id":"ATC-REPO-TEST-001","tier":"T1","profile":"test-repo","domain":"blockchain","layer":"L3","criticality":"C1","security_class":"S4","maturity_class":"A","canonical":True,"registry_exempt":False,"registry_status":None,"migrated_to":None}
def sample():
 return {"profile_version":"0.1.0-DRAFT","profile_key":"test-repo","repository":"test-repo","source_registry":"registry/repositories.yaml","registry_blob_sha":"a"*40,"registry_metadata":dict(ENTRY),"applicability":"MANDATORY","applicability_reason":"fixture","domain_profiles":["blockchain_protocol"],"delivery_status":"UNRESOLVED","verification_level":"PLANNED","gates":{g:{"state":"PENDING","evidence_refs":[]} for g in v.GATES},"acceptance_basis":"SCR-0127 (PROPOSED; owner decision pending)","findings":[],"verification_attestation":None}
class ProfileTests(unittest.TestCase):
 def test_valid_draft(self):self.assertEqual([],v.validate_profile(sample(),ENTRY))
 def test_unknown_domain(self):
  p=sample();p["domain_profiles"]=["parallel_domain"];self.assertTrue(any("unknown domain" in x for x in v.validate_profile(p,ENTRY)))
 def test_pass_requires_evidence(self):
  p=sample();p["gates"]["G5"]["state"]="PASS";self.assertTrue(any("PASS requires" in x for x in v.validate_profile(p,ENTRY)))
 def test_verified_requires_attestation(self):
  p=sample();p["verification_level"]="VERIFIED"
  for g in p["gates"].values():g["state"]="PASS";g["evidence_refs"]=[{"repository":"A-TownChain-Okosystems/test-repo","workflow":"ci.yml","workflow_id":1,"run_id":2,"run_attempt":1,"tested_sha":"b"*40,"source_commit_sha":"b"*40,"source_tree_sha":"c"*40}]
  self.assertTrue(any("verification_attestation" in x for x in v.validate_profile(p,ENTRY)))
 def test_registry_blob_sha_mismatch(self):
  p=sample();self.assertTrue(any("exact registry blob" in x for x in v.validate_profile(p,ENTRY,expected_registry_sha="d"*40)))
 def test_registry_mismatch(self):
  p=sample();p["registry_metadata"]["canonical"]=False;self.assertTrue(any("metadata mismatch" in x for x in v.validate_profile(p,ENTRY)))
 def test_na_reason_required(self):
  p=sample();p["applicability"]="NOT_APPLICABLE";p["applicability_reason"]="";self.assertTrue(any("applicability_reason" in x for x in v.validate_profile(p,ENTRY)))
if __name__=="__main__":unittest.main()
