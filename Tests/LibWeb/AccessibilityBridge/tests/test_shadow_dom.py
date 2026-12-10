"""What a shadow root renders, and what its slots take in, reaches the client."""

from __future__ import annotations

import gi

from harness import AccessibilityBridgeTestCase
from harness import wait_for
from harness import wait_for_descendant_by_role

gi.require_version("Atspi", "2.0")
from gi.repository import Atspi  # noqa: E402


class ShadowDomTests(AccessibilityBridgeTestCase):
    """shadow_slots.html holds a heading and a paragraph in a shadow root, and slots one of two light-DOM titles into
    the heading by manual assignment. Its button swaps the title in a second later, from a timer, so no DOM mutation
    comes with the change."""

    FIXTURE = "shadow_slots.html"

    def _heading_name(self):
        heading = wait_for_descendant_by_role(self.doc, Atspi.Role.HEADING)
        return heading.get_name() if heading is not None else None

    def test_shadow_content_and_manual_slot_assignment_reach_the_client(self):
        self.assertEqual(self._heading_name(), "First title")
        self.assertIsNotNone(wait_for_descendant_by_role(self.doc, Atspi.Role.PARAGRAPH))
        button = wait_for_descendant_by_role(self.doc, Atspi.Role.PUSH_BUTTON, name="Swap title later")
        self.assertIsNotNone(button, "no swap button in the tree")
        actions = [Atspi.Action.get_action_name(button, i) for i in range(Atspi.Action.get_n_actions(button))]
        index = next((i for i, action in enumerate(actions) if action.lower() in ("press", "click")), None)
        self.assertIsNotNone(index, f"the swap button has no press action; actions: {actions}")
        self.assertTrue(Atspi.Action.do_action(button, index), "pressing the swap button failed")
        self.assertTrue(
            wait_for(lambda: self._heading_name() == "Second title", timeout=5.0, description="the new title"),
            f"the heading still reads {self._heading_name()!r} after the slot took the second title",
        )
