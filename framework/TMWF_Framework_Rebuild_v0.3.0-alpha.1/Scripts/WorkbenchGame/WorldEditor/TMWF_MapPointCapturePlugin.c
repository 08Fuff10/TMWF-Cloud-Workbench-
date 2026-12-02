[WorkbenchPluginAttribute(name: "TMWF Capture Map Point", description: "Appends the selected World Editor entity position to the TMWF map-point candidate file.", category: "TMWF/Scenario", wbModules: { "WorldEditor" })]
class TMWF_MapPointCapturePlugin : WorldEditorPlugin
{
	[Attribute("point_id", desc: "Stable symbolic point ID, for example fob_alpha.")]
	protected string m_sPointId = "point_id";

	[Attribute("scenario", desc: "Map-point category, for example spawn, objective, extraction or scenario.")]
	protected string m_sCategory = "scenario";

	[Attribute("$profile:TMWF/map_points.tsv", desc: "Output candidate file.")]
	protected string m_sOutputPath = "$profile:TMWF/map_points.tsv";

	override void Configure()
	{
		Workbench.ScriptDialog("TMWF Capture Map Point", "Select one entity in World Editor, assign a symbolic point ID, then run the plugin.", this);
	}

	override void Run()
	{
		WorldEditor worldEditor = Workbench.GetModule(WorldEditor);
		if (!worldEditor)
			return;
		WorldEditorAPI api = worldEditor.GetApi();
		if (!api || api.GetSelectedEntitiesCount() != 1)
		{
			Workbench.Dialog("TMWF Map Point", "Select exactly one entity first.");
			return;
		}
		if (m_sPointId.IsEmpty())
		{
			Workbench.Dialog("TMWF Map Point", "Point ID cannot be empty.");
			return;
		}

		IEntitySource source = api.GetSelectedEntity(0);
		IEntity entity = api.SourceToEntity(source);
		if (!entity)
		{
			Workbench.Dialog("TMWF Map Point", "Selected editor entity has no runtime entity representation.");
			return;
		}

		vector origin = entity.GetOrigin();
		FileHandle file = FileIO.OpenFile(m_sOutputPath, FileMode.APPEND);
		if (!file)
		{
			Workbench.Dialog("TMWF Map Point", "Unable to open output file: " + m_sOutputPath);
			return;
		}
		file.WriteLine(m_sPointId + "|" + m_sCategory + "|" + origin[0].ToString() + "," + origin[1].ToString() + "," + origin[2].ToString());
		file.Close();
		Workbench.Dialog("TMWF Map Point", "Captured " + m_sPointId + " at " + origin.ToString());
	}
}
