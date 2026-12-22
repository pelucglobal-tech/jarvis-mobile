/**
 * Deterministic Promptfoo fixture provider.
 * Reads only fixture_output from the test case; never makes network calls.
 */
export default class RegiFixtureProvider {
  id() {
    return "regi-fixture-local";
  }

  async callApi(_prompt, context = {}) {
    const output = context?.vars?.fixture_output;
    if (typeof output !== "string" || !output.trim()) {
      return {
        error: "fixture_output_required",
        output: "",
      };
    }
    return {
      output,
      metadata: {
        provider: "local-fixture",
        networkCalls: 0,
        externalActions: false,
      },
    };
  }
}
