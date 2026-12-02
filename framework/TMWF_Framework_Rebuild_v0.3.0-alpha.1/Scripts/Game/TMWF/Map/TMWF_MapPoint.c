class TMWF_MapPoint
{
	string m_sId;
	string m_sCategory;
	vector m_vPosition;
	string m_sFactionId;

	void TMWF_MapPoint(string id, string category, vector position)
	{
		m_sId = id;
		m_sCategory = category;
		m_vPosition = position;
	}
}
