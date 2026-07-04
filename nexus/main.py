"""NEXUS — entry point. CLI or GUI mode."""
import sys


def main():
    if "--cli" in sys.argv:
        # CLI mode
        from nexus.core.agent import Agent
        from nexus.core.config import Config
        from nexus.tools.file_tools import FileTools
        from nexus.tools.bash_tool import BashTool
        from nexus.tools.system_tool import SystemTool

        config = Config()
        agent = Agent(config)
        agent.register_tool("file", FileTools())
        agent.register_tool("bash", BashTool())
        agent.register_tool("system", SystemTool())

        print("NEXUS: Loading model...")
        try:
            agent.start()
            print(f"NEXUS: Ready ({agent.llm.model_name})")
        except FileNotFoundError as e:
            print(f"NEXUS: {e}")
            sys.exit(1)

        print("NEXUS v0.1.0 — Type 'quit' to exit\n")
        try:
            while True:
                user_input = input("You: ").strip()
                if user_input.lower() in ("quit", "exit", "q"):
                    break
                if not user_input:
                    continue
                response = agent.chat(user_input)
                print(f"NEXUS: {response}\n")
        except KeyboardInterrupt:
            print("\nNEXUS: Bye!")
        finally:
            agent.close()
    else:
        # GUI mode (default)
        from nexus.app import main as app_main
        app_main()


if __name__ == "__main__":
    main()
