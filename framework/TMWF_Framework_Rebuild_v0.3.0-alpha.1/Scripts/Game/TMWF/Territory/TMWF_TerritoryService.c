class TMWF_TerritoryService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_Territory> m_Territories = new map<string, ref TMWF_Territory>();
	protected bool m_bEnabled;

	override string GetId() { return "Territory"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableObjectives; return true; }
	override void Shutdown() { m_Territories.Clear(); m_Context = null; }

	bool RegisterTerritory(TMWF_Territory territory)
	{
		if (!territory || territory.GetId().IsEmpty() || m_Territories.Contains(territory.GetId())) return false;
		m_Territories.Insert(territory.GetId(), territory); return true;
	}
	TMWF_Territory GetTerritory(string id) { return m_Territories.Get(id); }

	bool SetOwner(string id, string factionId)
	{
		TMWF_Territory territory = m_Territories.Get(id); if (!m_bEnabled || !territory) return false;
		string previous = territory.GetOwnerFactionId(); territory.SetOwnerFactionId(factionId); territory.SetCaptureProgress(0); territory.SetContestingFactionId(string.Empty);
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishTerritoryOwnerChanged(id, previous, factionId); return true;
	}

	bool AddCaptureProgress(string id, string attackingFactionId, float delta)
	{
		TMWF_Territory territory = m_Territories.Get(id); if (!territory || attackingFactionId.IsEmpty() || attackingFactionId == territory.GetOwnerFactionId()) return false;
		if (territory.GetContestingFactionId() != attackingFactionId) { territory.SetContestingFactionId(attackingFactionId); territory.SetCaptureProgress(0); }
		territory.SetCaptureProgress(territory.GetCaptureProgress() + delta);
		if (territory.GetCaptureProgress() >= 1) return SetOwner(id, attackingFactionId);
		return true;
	}
}
