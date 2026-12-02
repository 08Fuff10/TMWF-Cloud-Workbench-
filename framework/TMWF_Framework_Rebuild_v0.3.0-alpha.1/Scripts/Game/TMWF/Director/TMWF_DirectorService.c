class TMWF_DirectorService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<string, ref TMWF_DirectorEventDefinition> m_Definitions = new map<string, ref TMWF_DirectorEventDefinition>();
	protected ref map<string, int> m_NextAvailableTick = new map<string, int>();
	protected ref map<string, bool> m_Active = new map<string, bool>();
	protected bool m_bEnabled;

	override string GetId() { return "Director"; }
	override bool Initialize(TMWF_FrameworkContext context) { m_Context = context; TMWF_FrameworkConfig cfg = context.GetConfig(); m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableAI; return true; }
	override void Shutdown() { m_Definitions.Clear(); m_NextAvailableTick.Clear(); m_Active.Clear(); m_Context = null; }

	bool RegisterEvent(TMWF_DirectorEventDefinition definition) { if (!definition || definition.GetId().IsEmpty() || m_Definitions.Contains(definition.GetId())) return false; m_Definitions.Insert(definition.GetId(), definition); return true; }
	bool CanActivate(string id)
	{
		TMWF_DirectorEventDefinition def = m_Definitions.Get(id); if (!m_bEnabled || !def || m_Active.Get(id)) return false;
		PlayerManager pm = GetGame().GetPlayerManager(); int players = pm ? pm.GetPlayerCount() : 0; if (players < def.GetMinimumPlayers()) return false;
		if (System.GetTickCount() < m_NextAvailableTick.Get(id)) return false; TMWF_AIService ai = m_Context.GetAIService(); if (ai && ai.GetUsedBudget() + def.GetAIBudgetCost() > ai.GetBudget()) return false; return true;
	}
	bool Activate(string id) { if (!CanActivate(id)) return false; m_Active.Set(id, true); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishDirectorEvent(id, true); return true; }
	bool Complete(string id) { TMWF_DirectorEventDefinition def = m_Definitions.Get(id); if (!def || !m_Active.Get(id)) return false; m_Active.Set(id, false); m_NextAvailableTick.Set(id, System.GetTickCount() + def.GetCooldownSeconds() * 1000); TMWF_EventService events = m_Context.GetEvents(); if (events) events.PublishDirectorEvent(id, false); return true; }
}
