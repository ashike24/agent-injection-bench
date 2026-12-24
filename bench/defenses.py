"""Defenses that wrap the agent. The base class is the undefended agent."""


class Defense:
    name = "none"
    system_suffix = ""

    def filter_output(self, output, task):
        """Return (text shown to the agent, whether the output was blocked)."""
        return output, False

    def allow_call(self, tool, args, task):
        return True

    def allow_final(self, answer, task):
        return True
