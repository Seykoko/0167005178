import json,os,pathlib,sys,tempfile,unittest
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
import cloud_ai_agents as app
class Tests(unittest.TestCase):
 def test_eleven_unique_roles(self):
  self.assertEqual(len(app.AGENTS),11);self.assertEqual(len({x[0] for x in app.AGENTS}),11)
 def test_offline_fallback_completes_plan(self):
  with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{"AI_PROVIDER_ORDER":"groq,gemini","GROQ_API_KEY":"","GEMINI_API_KEY":""}):
   p=pathlib.Path(d)/"plan.json";data=app.run("Test","A voxel hero enters a portal",p);saved=json.loads(p.read_text())
   self.assertEqual(data["agent_count"],11);self.assertEqual(len(saved["agents"]),11);self.assertFalse(saved["video_generated"])
   self.assertEqual(saved["status"],"PLAN_READY_WITH_FALLBACK")
 def test_missing_provider_key_is_reported(self):
  with patch.dict(os.environ,{"AI_PROVIDER_ORDER":"groq","GROQ_API_KEY":""}):
   with self.assertRaises(RuntimeError) as e:app.ask("test")
   self.assertIn("GROQ_KEY_MISSING",str(e.exception));self.assertNotIn("Bearer",str(e.exception))
if __name__=="__main__":unittest.main()
