class TMWF_MigrationStep
{
	int m_iFromVersion;
	int m_iToVersion;
	string m_sDomain;

	void TMWF_MigrationStep(int fromVersion, int toVersion, string domain)
	{
		m_iFromVersion = fromVersion;
		m_iToVersion = toVersion;
		m_sDomain = domain;
	}

	bool Apply(TMWF_PersistentState state) { return state != null; }
}
