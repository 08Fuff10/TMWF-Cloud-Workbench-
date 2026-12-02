class TMWF_AIService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_AIProfile> m_Profiles = new map<string, ref TMWF_AIProfile>();
	protected ref map<string, ref TMWF_AIGroupRecord> m_Groups = new map<string, ref TMWF_AIGroupRecord>();
	protected int m_iBudget = 64;
	protected int m_iUsedBudget;
	protected int m_iNextGroupId = 1;
	protected bool m_bEnabled;

	override string GetId() { return "AI"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableAI; if (cfg) m_iBudget = cfg.m_iAIBudget; return true; }
	override void Shutdown() { m_Profiles.Clear(); m_Groups.Clear(); m_iUsedBudget = 0; m_Context = null; }

	bool RegisterProfile(TMWF_AIProfile profile) { if (!profile || profile.GetId().IsEmpty() || m_Profiles.Contains(profile.GetId())) return false; m_Profiles.Insert(profile.GetId(), profile); return true; }
	bool CanAllocate(string profileId, int units) { TMWF_AIProfile profile = m_Profiles.Get(profileId); if (!m_bEnabled || !profile || units <= 0) return false; return m_iUsedBudget + profile.GetUnitCost() * units <= m_iBudget; }

	TMWF_AIGroupRecord TrackGroup(string profileId, int units, vector position, IEntity groupEntity = null)
	{
		if (!CanAllocate(profileId, units)) return null; TMWF_AIProfile profile = m_Profiles.Get(profileId); string id = "AI-" + m_iNextGroupId.ToString(); m_iNextGroupId++;
		TMWF_AIGroupRecord record = new TMWF_AIGroupRecord(id, profileId, units, position, groupEntity); m_Groups.Insert(id, record); m_iUsedBudget += profile.GetUnitCost() * units;
		TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishAIGroupTracked(id, true); return record;
	}

	bool UntrackGroup(string id)
	{
		TMWF_AIGroupRecord record = m_Groups.Get(id); if (!record) return false; TMWF_AIProfile profile = m_Profiles.Get(record.GetProfileId()); if (profile) m_iUsedBudget -= profile.GetUnitCost() * record.GetUnits(); if (m_iUsedBudget < 0) m_iUsedBudget = 0;
		m_Groups.Remove(id); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishAIGroupTracked(id, false); return true;
	}
	int GetBudget() { return m_iBudget; }
	int GetUsedBudget() { return m_iUsedBudget; }
	int GetTrackedGroupCount() { return m_Groups.Count(); }
}
