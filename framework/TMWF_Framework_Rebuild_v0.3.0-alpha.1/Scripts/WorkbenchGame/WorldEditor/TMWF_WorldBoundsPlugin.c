[WorkbenchPluginAttribute(name: "TMWF World Bounds", description: "Reports current world bounds for map-adapter setup.", category: "TMWF", wbModules: { "WorldEditor" })]
class TMWF_WorldBoundsPlugin : WorldEditorPlugin
{
	override void Run()
	{
		WorldEditor worldEditor = Workbench.GetModule(WorldEditor);
		if (!worldEditor)
			return;
		vector minimum;
		vector maximum;
		worldEditor.GetWorldBounds(minimum, maximum);
		string report = "World bounds: min=" + minimum.ToString() + " max=" + maximum.ToString();
		Print(report);
		Workbench.Dialog("TMWF World Bounds", report);
	}
}
