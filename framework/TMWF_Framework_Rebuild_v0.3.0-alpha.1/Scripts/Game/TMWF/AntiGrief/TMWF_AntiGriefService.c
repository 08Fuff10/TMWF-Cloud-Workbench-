class TMWF_AntiGriefService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<int, ref TMWF_AntiGriefRecord> m_Records = new map<int, ref TMWF_AntiGriefRecord>();
	protected bool m_bEnabled;
	protected int m_iWarnThreshold;
	protected int m_iRestrictThreshold;
	protected int m_iKickThreshold;

	override string GetId() { return "AntiGrief"; }
	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnableAntiGrief;
		if (cfg)
		{
			m_iWarnThreshold = cfg.m_iAntiGriefWarningThreshold;
			m_iRestrictThreshold = cfg.m_iAntiGriefRestrictionThreshold;
			m_iKickThreshold = cfg.m_iAntiGriefKickThreshold;
		}
		TMWF_EventService events = context.GetEvents();
		if (events) events.GetOnPlayerKilled().Insert(OnPlayerKilled);
		return true;
	}
	override void Shutdown()
	{
		if (m_Context)
		{
			TMWF_EventService events = m_Context.GetEvents();
			if (events) events.GetOnPlayerKilled().Remove(OnPlayerKilled);
		}
		m_Records.Clear();
		m_Context = null;
	}

	TMWF_EAntiGriefAction RecordIncident(int playerId, TMWF_EAntiGriefIncident incident, int points)
	{
		if (!m_bEnabled || playerId <= 0 || points <= 0) return TMWF_EAntiGriefAction.NONE;
		TMWF_AdminService admins = m_Context.GetAdminService();
		if (admins && admins.IsExemptFromAntiGrief(playerId)) return TMWF_EAntiGriefAction.NONE;
		TMWF_AntiGriefRecord record = m_Records.Get(playerId);
		if (!record)
		{
			record = new TMWF_AntiGriefRecord();
			m_Records.Insert(playerId, record);
		}
		record.m_iScore += points;
		record.m_iLastIncidentTick = System.GetTickCount();
		if (incident == TMWF_EAntiGriefIncident.TEAMKILL) record.m_iTeamKills++;
		TMWF_EAntiGriefAction action = Evaluate(record.m_iScore);
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishAntiGriefAction(playerId, action, record.m_iScore);
		return action;
	}

	int GetScore(int playerId) { TMWF_AntiGriefRecord r = m_Records.Get(playerId); if (!r) return 0; return r.m_iScore; }

	protected TMWF_EAntiGriefAction Evaluate(int score)
	{
		if (score >= m_iKickThreshold) return TMWF_EAntiGriefAction.KICK_RECOMMENDED;
		if (score >= m_iRestrictThreshold) return TMWF_EAntiGriefAction.RESTRICT;
		if (score >= m_iWarnThreshold) return TMWF_EAntiGriefAction.WARN;
		return TMWF_EAntiGriefAction.NONE;
	}

	protected void OnPlayerKilled(SCR_InstigatorContextData data)
	{
		if (!m_bEnabled || !data) return;
		if (Replication.IsRunning() && !Replication.IsServer()) return;
		if (!data.DoesPlayerKillCountAsTeamKill()) return;
		int playerId = data.GetKillerPlayerID();
		if (playerId > 0) RecordIncident(playerId, TMWF_EAntiGriefIncident.TEAMKILL, 10);
	}
}
