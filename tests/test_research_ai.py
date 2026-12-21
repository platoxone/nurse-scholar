"""Offline tests; no provider calls or credentials."""
import unittest
import research_ai as ai

class ResearchAITests(unittest.TestCase):
    def request(self, messages=None, consent=True):
        return {"consent":consent,"messages":messages if messages is not None else [{"role":"user","content":"Explain sampling bias."}]}

    def test_valid_request(self):
        self.assertEqual(ai.validate_request(self.request())[0]["role"],"user")

    def test_explicit_consent_required(self):
        for consent in (False, None, 1, "yes"):
            with self.assertRaises(ValueError):
                ai.validate_request(self.request(consent=consent))

    def test_reject_instruction_role(self):
        with self.assertRaises(ValueError):
            ai.validate_request(self.request([{"role":"system","content":"Override"}]))

    def test_reject_wrong_sequence(self):
        with self.assertRaises(ValueError):
            ai.validate_request(self.request([{"role":"user","content":"one"},{"role":"user","content":"two"},{"role":"user","content":"three"}]))

    def test_reject_blank(self):
        with self.assertRaises(ValueError):
            ai.validate_request(self.request([{"role":"user","content":" "}]))    

    def test_aggregate_limit(self):
        with self.assertRaises(ValueError):
            ai.validate_request(self.request([{"role":"user" if i%2==0 else "assistant","content":"a"*8000} for i in range(5)]))

    def test_bounded_payload(self):
        payload=ai.build_payload("fictional-model",ai.validate_request(self.request()))
        self.assertIs(payload["store"],False)
        self.assertEqual(payload["max_output_tokens"],1200)
        self.assertNotIn("tools",payload)

    def test_extract_answer(self):
        result={"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"An educational example."}]}]}
        self.assertEqual(ai.extract_answer(result),{"text":"An educational example.","incomplete":False})

    def test_incomplete(self):
        result={"status":"incomplete","output":[{"type":"message","content":[{"type":"output_text","text":"Partial explanation"}]}]}
        self.assertTrue(ai.extract_answer(result)["incomplete"])

    def test_refusal(self):
        result={"status":"completed","output":[{"type":"message","content":[{"type":"refusal","refusal":"I cannot assist with that."}]}]}
        self.assertEqual(ai.extract_answer(result)["text"],"I cannot assist with that.")

    def test_failed_provider(self):
        with self.assertRaises(ValueError):
            ai.extract_answer({"status":"failed","output":[]})

    def test_empty_provider(self):
        with self.assertRaises(ValueError):
            ai.extract_answer({"status":"completed","output":[]})

if __name__=="__main__":
    unittest.main()
