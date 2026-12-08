# LangGraph Elevator Pitch (about 75 seconds)

## Full script

**1. Hook (0:00, look at the class)**

A basic chatbot takes one question and gives one answer. A real agent has to loop: think, use a tool, check the result, and decide what's next. That's what LangGraph is for.

**2. What it is (0:11, point at the title)**

LangGraph is a Python framework for building AI agents as graphs: a shared State, nodes that do the work, and edges that decide what runs next. Compared to higher-level tools like CrewAI, nothing's hidden. You control every branch and every loop.

**3. How it works (0:26, point at the diagram)**

Here's the core loop. The agent calls the LLM. If it needs a tool, it goes to the tools node and comes back with the result. When it's done, it goes to END.

**4. What I built (0:38, point at the bottom row)**

I started with plain Python graphs, like routers, loops, and a higher-or-lower guessing game. Then I built LLM agents: a chatbot with memory, a ReAct agent, and a drafter that wrote and saved an email.

**5. Highlight: RAG resume agent (0:52)**

My favorite was a RAG agent. I loaded my own resume PDF into a Chroma database, gave the agent a search tool, and asked how to improve my resume for ATS systems. It pulled the right sections and came back with specific tips, like adding a dedicated skills section.

**6. Close (1:09)**

If you want an agent that follows the steps you design, LangGraph gives you that control. Thanks!

---

## One-glance version

1. **Hook:** chatbots answer once, but agents have to loop. That's LangGraph.
2. **What:** a Python framework where agents are graphs of State, nodes, and edges. More control than CrewAI.
3. **Diagram:** agent, then tools, then back to agent, then END when done.
4. **Built:** guessing game, chatbot with memory, ReAct agent, drafter that saved an email.
5. **Highlight:** RAG over my resume PDF in Chroma, which gave ATS tips like adding a skills section.
6. **Close:** an agent that follows the steps you design. Thanks!

## Timing tips

- Read at a normal pace. If you're under 60 seconds, slow down on the diagram and the RAG highlight.
- If you're running long, cut the CrewAI line in part 2.
