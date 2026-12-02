[WorkbenchPluginAttribute(name: "TMWF Export Asset Candidates", description: "Exports selected Resource Manager resources as verified TMWF asset-catalog candidates.", category: "TMWF/Scenario", wbModules: { "ResourceManager" })]
class TMWF_AssetCatalogExportPlugin : ResourceManagerPlugin
{
	[Attribute("asset", desc: "Symbolic asset ID prefix. Multiple selections receive a numeric suffix.")]
	protected string m_sSymbolicPrefix = "asset";

	[Attribute("generic", desc: "Asset category written to the candidate file.")]
	protected string m_sCategory = "generic";

	[Attribute("vanilla", desc: "Provider label, for example vanilla or a content-pack ID.")]
	protected string m_sProvider = "vanilla";

	[Attribute("$profile:TMWF/asset_candidates.tsv", desc: "Output candidate file.")]
	protected string m_sOutputPath = "$profile:TMWF/asset_candidates.tsv";

	protected ref array<ResourceName> m_ResourceNames;
	protected ref array<string> m_FilePaths;

	override void Configure()
	{
		Workbench.ScriptDialog("TMWF Export Asset Candidates", "Select resources in Resource Manager. The plugin exports actual ResourceNames; it never invents them.", this);
	}

	override void Run()
	{
		ResourceManager resourceManager = Workbench.GetModule(ResourceManager);
		if (!resourceManager)
			return;
		m_ResourceNames = {};
		m_FilePaths = {};
		resourceManager.GetResourceBrowserSelection(OnResourceSelected, false);
		if (m_ResourceNames.IsEmpty())
		{
			Workbench.Dialog("TMWF Asset Candidates", "No resources are selected.");
			return;
		}

		FileHandle file = FileIO.OpenFile(m_sOutputPath, FileMode.APPEND);
		if (!file)
		{
			Workbench.Dialog("TMWF Asset Candidates", "Unable to open output file: " + m_sOutputPath);
			return;
		}

		int written;
		for (int i = 0; i < m_ResourceNames.Count(); i++)
		{
			ResourceName resourceName = m_ResourceNames[i];
			if (resourceName == ResourceName.Empty)
				continue;
			string symbolicId = m_sSymbolicPrefix;
			if (m_ResourceNames.Count() > 1)
				symbolicId += "." + (i + 1).ToString();
			string filePath = i < m_FilePaths.Count() ? m_FilePaths[i] : string.Empty;
			file.WriteLine(symbolicId + "|" + m_sCategory + "|" + m_sProvider + "|" + resourceName + "|" + filePath);
			written++;
		}
		file.Close();
		Workbench.Dialog("TMWF Asset Candidates", "Exported " + written.ToString() + " verified resource candidate(s).");
	}

	protected void OnResourceSelected(ResourceName resName, string filePath = "")
	{
		m_ResourceNames.Insert(resName);
		m_FilePaths.Insert(filePath);
	}
}
