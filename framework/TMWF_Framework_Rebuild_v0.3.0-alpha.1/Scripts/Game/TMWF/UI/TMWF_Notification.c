class TMWF_Notification
{
	int m_iPlayerId;
	string m_sLocalizationKey;
	ref array<string> m_Arguments = new array<string>();

	void TMWF_Notification(int playerId, string localizationKey)
	{
		m_iPlayerId = playerId;
		m_sLocalizationKey = localizationKey;
	}
}
