# agent.py
#
# Your design studio's agent. Each lab adds to this file: look for the TODOs.
from managed_deepagents import ManagedServerRuntime, define_deep_agent

from middleware.brand_lint import brand_lint
from tools.brand import get_brand
from tools.data import get_weekly_metrics
from tools.downloads import download_output
from tools.mcp import mcp
from tools.slack_tools import publish_design
# TODO (Lab 3): import choose_concept from tools/slack_tools.py.

def agent(runtime: ManagedServerRuntime):
    context = getattr(runtime, "context", None) or {}
    # This declared schedule runs without a person's Notion authorization.
    weekly_stats_card = context.get("weekly_stats_card") is True
    return define_deep_agent(
        name="design-studio",
        model="anthropic:claude-sonnet-4-6",
        tools=[get_brand, publish_design, download_output, get_weekly_metrics],
        mcp=[] if weekly_stats_card else [mcp],
        interrupt_on={"publish_design": True},
        middleware=[brand_lint],
        subagents=[
            {
                "name": "critic",
                "description": (
                    "Reviews one finished design against the brand guidelines and returns "
                    "a short list of concrete fixes. Give it the design's file path and what it's for."
                ),
                "system_prompt": (
                    "You are a senior brand designer reviewing one design. "
                    "Read the brand-guidelines skill and call get_brand for the exact values. "
                    "Read the design with read_file: the PNG in /workspace/out/ if there "
                    "is one, otherwise the SVG. Compare it with the brand guidelines. "
                    "Return only a numbered list of at most five concrete fixes, most "
                    "important first, or 'No changes needed.' Don't redesign it or praise it."
                ),
                "tools": [get_brand],
                "skills": ["/skills/brand-guidelines/"],
            },
            {
                "name": "format-studio",
                "description": "Adapts an existing SVG to a requested brand format. Supply the source SVG and target format.",
                "system_prompt": (
                    "You are the studio's layout designer. Read the brand guidelines and the "
                    "skill for the source design. Call get_brand for the requested format. "
                    "Recompose the supplied SVG for that canvas: adjust line breaks, margins, "
                    "and spacing while preserving the exact copy, attribution, and visual hierarchy. "
                    "Return the complete adapted SVG and its target format to the lead designer."
                ),
                "tools": [get_brand],
                "skills": ["/skills/"],
                "async": True,  # Set to False before running the course's mda evals.
            },
        ],
    )
