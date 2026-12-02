[WorkbenchPluginAttribute(name: "TMWF Project Audit", description: "Reports basic TMWF project source counts.", category: "TMWF", wbModules: { "ResourceManager" })]
class TMWF_ProjectAuditPlugin : WorkbenchPlugin
{
	override void Run()
	{
		array<string> files = {};
		System.FindFiles(files.Insert, "$TMWFFramework:Scripts/Game/TMWF", ".c");
		string report = "TMWF Framework | Game scripts found: " + files.Count().ToString();
		Print(report);
		Workbench.Dialog("TMWF Project Audit", report);
	}
}
