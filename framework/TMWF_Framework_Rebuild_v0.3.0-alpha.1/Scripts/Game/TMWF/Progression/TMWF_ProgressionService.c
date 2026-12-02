class TMWF_ProgressionService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref array<ref TMWF_RankDefinition> m_Ranks = new array<ref TMWF_RankDefinition>();
	protected ref map<int, ref TMWF_PlayerProgress> m_PlayerProgress = new map<int, ref TMWF_PlayerProgress>();
	protected bool m_bEnabled;

	override string GetId() { return "Progression"; }

	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		TMWF_FrameworkConfig cfg = context.GetConfig();
		m_bEnabled = cfg && cfg.m_bEnableGameplayServices && cfg.m_bEnableProgression;
		RegisterDefaultRanks();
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
		m_Ranks.Clear();
		m_PlayerProgress.Clear();
		m_Context = null;
	}

	TMWF_PlayerProgress GetProgress(int playerId, bool create = true)
	{
		TMWF_PlayerProgress progress = m_PlayerProgress.Get(playerId);
		if (!progress && create && playerId > 0)
		{
			progress = new TMWF_PlayerProgress();
			m_PlayerProgress.Insert(playerId, progress);
		}
		return progress;
	}

	void AddXP(int playerId, int amount)
	{
		if (!m_bEnabled || playerId <= 0) return;
		TMWF_PlayerProgress progress = GetProgress(playerId);
		int oldRank = progress.m_iRankIndex;
		progress.AddXP(amount);
		progress.m_iRankIndex = CalculateRankIndex(progress.m_iXP);
		Publish(playerId, progress);
		MarkDirty();
		if (oldRank != progress.m_iRankIndex)
			TMWF_Log.Info("PROGRESSION", "Rank changed for player " + playerId.ToString());
	}

	void AddScore(int playerId, int amount)
	{
		if (!m_bEnabled || playerId <= 0) return;
		TMWF_PlayerProgress progress = GetProgress(playerId);
		progress.AddScore(amount);
		Publish(playerId, progress);
		MarkDirty();
	}

	int GetXP(int playerId) { TMWF_PlayerProgress p = GetProgress(playerId, false); if (!p) return 0; return p.m_iXP; }
	int GetScore(int playerId) { TMWF_PlayerProgress p = GetProgress(playerId, false); if (!p) return 0; return p.m_iScore; }
	int GetRankIndex(int playerId) { TMWF_PlayerProgress p = GetProgress(playerId, false); if (!p) return 0; return p.m_iRankIndex; }
	TMWF_RankDefinition GetRank(int index) { if (index < 0 || index >= m_Ranks.Count()) return null; return m_Ranks[index]; }

	protected void RegisterDefaultRanks()
	{
		m_Ranks.Insert(new TMWF_RankDefinition("Recruit", "Recruit", 0));
		m_Ranks.Insert(new TMWF_RankDefinition("Private", "Private", 500));
		m_Ranks.Insert(new TMWF_RankDefinition("Corporal", "Corporal", 1500));
		m_Ranks.Insert(new TMWF_RankDefinition("Sergeant", "Sergeant", 3500));
		m_Ranks.Insert(new TMWF_RankDefinition("Lieutenant", "Lieutenant", 7500));
		m_Ranks.Insert(new TMWF_RankDefinition("Captain", "Captain", 15000));
	}

	protected int CalculateRankIndex(int xp)
	{
		int result;
		for (int i = 0; i < m_Ranks.Count(); i++)
		{
			if (xp < m_Ranks[i].m_iThresholdXP) break;
			result = i;
		}
		return result;
	}

	protected void OnPlayerKilled(SCR_InstigatorContextData data)
	{
		if (!m_bEnabled || !data) return;
		if (Replication.IsRunning() && !Replication.IsServer()) return;
		int victimId = data.GetVictimPlayerID();
		int killerId = data.GetKillerPlayerID();
		if (victimId > 0)
		{
			TMWF_PlayerProgress victim = GetProgress(victimId);
			victim.m_iDeaths++;
		}
		if (killerId <= 0) return;
		TMWF_PlayerProgress killer = GetProgress(killerId);
		if (data.DoesPlayerKillCountAsTeamKill())
		{
			killer.m_iTeamKills++;
			killer.AddScore(-100);
			killer.AddXP(-100);
		}
		else if (killerId != victimId)
		{
			killer.m_iKills++;
			killer.AddScore(100);
			killer.AddXP(100);
		}
		killer.m_iRankIndex = CalculateRankIndex(killer.m_iXP);
		Publish(killerId, killer);
		MarkDirty();
	}

	protected void Publish(int playerId, TMWF_PlayerProgress progress)
	{
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishProgressionChanged(playerId, progress.m_iXP, progress.m_iRankIndex);
	}

	protected void MarkDirty()
	{
		TMWF_EventService events = m_Context.GetEvents();
		if (events) events.PublishPersistenceDirty("Progression");
	}
}
