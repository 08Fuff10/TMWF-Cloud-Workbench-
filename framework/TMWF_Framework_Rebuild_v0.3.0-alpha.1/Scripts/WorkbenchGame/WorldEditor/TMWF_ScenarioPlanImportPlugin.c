[WorkbenchPluginAttribute(name: "TMWF Import Scenario Plan", description: "Validates a TMWF scenario plan and optionally creates resolved ENTITY directives in the current world.", category: "TMWF/Scenario", wbModules: { "WorldEditor" })]
class TMWF_ScenarioPlanImportPlugin : WorldEditorPlugin
{
	[Attribute("$profile:TMWF/Scenarios/current.tmwfplan", desc: "Scenario plan path.")]
	protected string m_sPlanPath;

	[Attribute("1", UIWidgets.CheckBox, "Validate only. No entities are created.")]
	protected bool m_bDryRun = true;

	[Attribute("0", UIWidgets.CheckBox, "Allow a non-dry-run import when UNRESOLVED_ASSET directives exist.")]
	protected bool m_bAllowUnresolvedAssets = false;

	override void Configure()
	{
		Workbench.ScriptDialog("TMWF Scenario Plan Import", "Configure the scenario plan importer. Dry Run is deliberately enabled by default.", this);
	}

	override void Run()
	{
		Execute(m_sPlanPath, m_bDryRun, false);
	}

	override void RunCommandline()
	{
		WorldEditor worldEditor = Workbench.GetModule(WorldEditor);
		if (!worldEditor)
			return;

		string planPath = m_sPlanPath;
		string dryRun = "1";
		string autoClose = "0";
		worldEditor.GetCmdLine("-tmwfPlan", planPath);
		worldEditor.GetCmdLine("-tmwfDryRun", dryRun);
		worldEditor.GetCmdLine("-autoclose", autoClose);
		bool success = Execute(planPath, dryRun.ToInt() != 0, true);
		if (autoClose == "1")
			Workbench.Exit(success ? 0 : 1);
	}

	protected bool Execute(string planPath, bool dryRun, bool commandLine)
	{
		if (planPath.IsEmpty())
			return Finish(false, "Scenario plan path is empty", commandLine);

		FileHandle file = FileIO.OpenFile(planPath, FileMode.READ);
		if (!file)
			return Finish(false, "Unable to open scenario plan: " + planPath, commandLine);

		string line;
		bool headerRead = false;
		int entityCount;
		int unresolvedCount;
		int directiveCount;
		ref array<string> entityLines = {};

		while (file.ReadLine(line) >= 0)
		{
			if (line.IsEmpty())
				continue;

			ref array<string> tokens = {};
			line.Split("|", tokens, false);
			if (!headerRead)
			{
				headerRead = true;
				if (tokens.Count() != 2 || tokens[0] != "TMWF_PLAN" || tokens[1].ToInt() != TMWF_Version.SCENARIO_PLAN_VERSION)
				{
					file.Close();
					return Finish(false, "Unsupported or invalid TMWF plan header", commandLine);
				}
				continue;
			}

			directiveCount++;
			if (tokens[0] == "UNRESOLVED_ASSET")
				unresolvedCount++;
			else if (tokens[0] == "ENTITY")
			{
				entityCount++;
				entityLines.Insert(line);
			}
		}
		file.Close();

		if (!headerRead)
			return Finish(false, "Scenario plan is empty", commandLine);
		if (!dryRun && unresolvedCount > 0 && !m_bAllowUnresolvedAssets)
			return Finish(false, "Import blocked: plan contains " + unresolvedCount.ToString() + " unresolved asset directive(s)", commandLine);

		if (!dryRun && entityLines.Count() > 0)
		{
			WorldEditor worldEditor = Workbench.GetModule(WorldEditor);
			if (!worldEditor)
				return Finish(false, "World Editor module is unavailable", commandLine);
			WorldEditorAPI api = worldEditor.GetApi();
			if (!api)
				return Finish(false, "World Editor API is unavailable", commandLine);

			api.BeginEntityAction("TMWF scenario import");
			int created;
			foreach (string entityLine : entityLines)
			{
				ref array<string> row = {};
				entityLine.Split("|", row, false);
				if (row.Count() < 5)
					continue;
				vector coords = ParseVector(row[3]);
				vector angles = ParseVector(row[4]);
				IEntitySource source = api.CreateEntity(row[2], row[1], api.GetCurrentEntityLayerId(), null, coords, angles);
				if (source)
					created++;
			}
			api.EndEntityAction();
			if (created != entityCount)
				return Finish(false, "Only " + created.ToString() + " of " + entityCount.ToString() + " resolved entities were created", commandLine);
		}

		string mode = dryRun ? "DRY RUN" : "IMPORT";
		string report = mode + " passed | directives=" + directiveCount.ToString() + " | entities=" + entityCount.ToString() + " | unresolved=" + unresolvedCount.ToString();
		return Finish(true, report, commandLine);
	}

	protected vector ParseVector(string value)
	{
		string normalized = value;
		normalized.Replace(",", " ");
		return normalized.ToVector();
	}

	protected bool Finish(bool success, string message, bool commandLine)
	{
		Print("TMWF Scenario Import | " + message, success ? LogLevel.NORMAL : LogLevel.ERROR);
		if (!commandLine)
			Workbench.Dialog(success ? "TMWF Scenario Import" : "TMWF Scenario Import Failed", message);
		return success;
	}
}
