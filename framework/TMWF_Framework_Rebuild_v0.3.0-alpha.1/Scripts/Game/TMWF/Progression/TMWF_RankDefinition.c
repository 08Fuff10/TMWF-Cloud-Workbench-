class TMWF_RankDefinition
{
	string m_sId;
	string m_sDisplayName;
	int m_iThresholdXP;

	void TMWF_RankDefinition(string id, string displayName, int thresholdXP)
	{
		m_sId = id;
		m_sDisplayName = displayName;
		m_iThresholdXP = thresholdXP;
	}
}
