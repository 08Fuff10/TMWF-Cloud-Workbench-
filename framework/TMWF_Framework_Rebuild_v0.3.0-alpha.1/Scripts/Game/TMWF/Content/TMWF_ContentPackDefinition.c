class TMWF_ContentPackDefinition
{
	string m_sId;
	string m_sVersion;
	int m_iRequiredFrameworkAPI;
	ref array<string> m_RequiredPacks = new array<string>();

	void TMWF_ContentPackDefinition(string id, string version, int requiredFrameworkAPI = 1)
	{
		m_sId = id;
		m_sVersion = version;
		m_iRequiredFrameworkAPI = requiredFrameworkAPI;
	}
}
