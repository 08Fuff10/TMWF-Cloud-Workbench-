class TMWF_PlayerProgress
{
	int m_iXP;
	int m_iScore;
	int m_iRankIndex;
	int m_iKills;
	int m_iDeaths;
	int m_iTeamKills;
	int m_iObjectives;

	void AddXP(int amount) { m_iXP = Math.Max(0, m_iXP + amount); }
	void AddScore(int amount) { m_iScore += amount; }
}
