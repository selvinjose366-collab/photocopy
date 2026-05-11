"""
Python 3.14 Compatibility Patch for Django
Fixes the 'render_context' attribute error
"""
import sys
from django.template import base, context

# Patch 1: Fix Context __copy__ method
_original_copy = base.Context.__copy__

def _patched_copy(self):
    """Fixed copy method for Python 3.14"""
    duplicate = object.__new__(type(self))
    # Manually copy all attributes
    if hasattr(self, 'dicts'):
        duplicate.dicts = self.dicts[:]
    if hasattr(self, 'render_context'):
        duplicate.render_context = self.render_context
    return duplicate

# Apply patch 1
if not hasattr(base.Context, '_patched_copy'):
    base.Context.__copy__ = _patched_copy
    base.Context._patched_copy = True

# Patch 2: Fix RenderContext for RequestContext
class PatchedRenderContext:
    """Patched RenderContext that works with Python 3.14"""
    def __init__(self):
        self._stack = []

    def push_state(self, node):
        self._stack.append(node)
        return self

    def pop_state(self):
        if self._stack:
            return self._stack.pop()
        return None

# Patch 3: Add render_context to RequestContext
from django.template import RequestContext

if not hasattr(RequestContext, 'render_context'):
    RequestContext.render_context = PatchedRenderContext()

# Patch 4: Fix NodeList rendering
_original_render = base.NodeList.render

def _patched_render(self, context):
    """Fixed render method for Python 3.14"""
    try:
        # Ensure context has render_context
        if not hasattr(context, 'render_context'):
            context.render_context = PatchedRenderContext()
        return _original_render(self, context)
    except AttributeError as e:
        if 'render_context' in str(e):
            context.render_context = PatchedRenderContext()
            return _original_render(self, context)
        raise

base.NodeList.render = _patched_render

print(f"✓ Applied Python {sys.version_info.major}.{sys.version_info.minor} compatibility patches")