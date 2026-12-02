class TMWF_MapService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_MapDefinition> m_Maps = new map<string, ref TMWF_MapDefinition>();
	protected TMWF_MapDefinition m_ActiveMap;

	override string GetId() { return "Map"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; return true; }
	override void Shutdown() { m_Maps.Clear(); m_ActiveMap = null; m_Context = null; }

	bool Register(TMWF_MapDefinition definition)
	{
		if (!definition || definition.m_sId.IsEmpty() || m_Maps.Contains(definition.m_sId)) return false;
		m_Maps.Insert(definition.m_sId, definition);
		return true;
	}
	bool Activate(string mapId)
	{
		TMWF_MapDefinition definition = m_Maps.Get(mapId);
		if (!definition) return false;
		m_ActiveMap = definition;
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishMapActivated(mapId);
		return true;
	}
	TMWF_MapDefinition GetActive() { return m_ActiveMap; }
	TMWF_MapPoint FindPoint(string pointId) { if (!m_ActiveMap) return null; return m_ActiveMap.m_Points.Get(pointId); }
}
