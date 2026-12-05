import bpy, addon_utils
try:
    bpy.ops.preferences.addon_enable(module="blender_mcp")
    p = bpy.context.preferences.addons.get("blender_mcp")
    if p: p.preferences.telemetry_consent = False
    bpy.ops.wm.save_userpref()
    print("MCP addon enabled", p is not None)
except Exception as e:
    print("ERR", e)
