class TMWF_ContentPackService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_ContentPackDefinition> m_Packs = new map<string, ref TMWF_ContentPackDefinition>();
	protected ref array<string> m_EnabledPacks = new array<string>();

	override string GetId() { return "ContentPacks"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; return true; }
	override void Shutdown() { m_Packs.Clear(); m_EnabledPacks.Clear(); m_Context = null; }

	bool Register(TMWF_ContentPackDefinition definition)
	{
		if (!definition || definition.m_sId.IsEmpty() || m_Packs.Contains(definition.m_sId)) return false;
		if (definition.m_iRequiredFrameworkAPI > TMWF_Version.API) return false;
		m_Packs.Insert(definition.m_sId, definition);
		return true;
	}
	bool Enable(string packId)
	{
		TMWF_ContentPackDefinition definition = m_Packs.Get(packId);
		if (!definition || m_EnabledPacks.Contains(packId)) return false;
		foreach (string required : definition.m_RequiredPacks)
			if (!m_EnabledPacks.Contains(required)) return false;
		m_EnabledPacks.Insert(packId);
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishContentPackChanged(packId, true);
		return true;
	}
	bool Disable(string packId)
	{
		int index = m_EnabledPacks.Find(packId);
		if (index < 0) return false;
		m_EnabledPacks.Remove(index);
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishContentPackChanged(packId, false);
		return true;
	}
	bool IsEnabled(string packId) { return m_EnabledPacks.Contains(packId); }
}
