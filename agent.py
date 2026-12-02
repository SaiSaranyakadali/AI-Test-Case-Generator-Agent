import json
from langchain_ollama import ChatOllama
from prompts import ANALYZE_PROMPT, GENERATE_PROMPT
from test_case_generator import parse_json_response, validate_analysis, validate_test_cases

class AgentError(Exception):
    """Raised when the local AI agent cannot complete a safe generation."""

class TestCaseAgent:
    def __init__(self, model_name="llama3.2", temperature=0):
        self.llm = ChatOllama(
            model=model_name,
            temperature=temperature,
            format="json"
        )

    def _invoke_json(self, prompt):
        try:
            response = self.llm.invoke(prompt)
            content = response.content if hasattr(response, "content") else str(response)
            return parse_json_response(content)
        except Exception as exc:
            raise AgentError(
                "Could not get a valid response from Ollama. Check that Ollama is running, "
                "the selected model is installed, and try again. Details: " + str(exc)
            ) from exc

    def run(self, requirement):
        # Agent action 1: understand the requirement and select scenario categories.
        analysis_prompt = ANALYZE_PROMPT.format(requirement=requirement)
        analysis = validate_analysis(self._invoke_json(analysis_prompt))

        # Agent action 2: generate test cases using the analysis from action 1.
        generation_prompt = GENERATE_PROMPT.format(
            requirement=requirement,
            analysis=json.dumps(analysis, ensure_ascii=False)
        )
        cases = validate_test_cases(self._invoke_json(generation_prompt))
        return {"analysis": analysis, "test_cases": cases}
