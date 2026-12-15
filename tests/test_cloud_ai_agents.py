import json, os, pathlib, sys, tempfile, unittest
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import cloud_ai_agents as agents
import cloud_video as video
class AgentTests(unittest.TestCase):
    def test_eleven_unique_specialist_roles(self):
        self.assertEqual(len(agents.AGENTS),11)
        self.assertEqual(len({x[0] for x in agents.AGENTS}),11)
    def test_missing_key_fails_without_fake_fallback(self):
        with patch.dict(os.environ,{"ZHIPU_API_KEY":""}):
            with self.assertRaisesRegex(RuntimeError,"ZHIPU_API_KEY_MISSING"):agents.ask("test")
    def test_plan_requires_real_hosted_responses(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{"ZHIPU_API_KEY":"test-key"}):
            with patch.object(agents,"ask",return_value="Hosted model output"):
                path=pathlib.Path(tmp)/"plan.json";data=agents.run("Test","A voxel hero opens a portal",path);saved=json.loads(path.read_text())
                self.assertEqual(data["status"],"AI_PLAN_READY");self.assertEqual(saved["agent_count"],11)
                self.assertTrue(all(a["provider"]=="zhipu" for a in saved["agents"]));self.assertFalse(saved["video_generated"])
class VideoTests(unittest.TestCase):
    def test_prompt_uses_visual_specialist_outputs(self):
        plan={"agents":[{"role":"Visual Prompt Engineer","output":"A cinematic voxel hero runs through a forest."},{"role":"Audio Designer","output":"Soft ambient sound."}]}
        prompt=video.make_prompt(plan,"Voxel Test");self.assertIn("cinematic voxel hero",prompt);self.assertIn("Voxel Test",prompt)
    def test_video_url_extraction(self):
        self.assertEqual(video.video_url({"video_result":[{"url":"https://example.com/video.mp4"}]}),"https://example.com/video.mp4")
    def test_plan_gate_rejects_fallback_or_wrong_agent_count(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{"ZHIPU_API_KEY":"test-key"}):
            path=pathlib.Path(tmp)/"plan.json";path.write_text(json.dumps({"status":"PLAN_READY_WITH_FALLBACK","agent_count":11,"agents":[]}))
            with self.assertRaisesRegex(RuntimeError,"verified 11-agent"):video.run(path,"Test",pathlib.Path(tmp)/"x.mp4",pathlib.Path(tmp)/"qc.json")
if __name__=="__main__":unittest.main()
