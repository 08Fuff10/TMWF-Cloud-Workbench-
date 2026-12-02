class TMWF_MapDefinition
{
	string m_sId;
	string m_sWorldName;
	ref map<string, ref TMWF_MapPoint> m_Points = new map<string, ref TMWF_MapPoint>();

	void TMWF_MapDefinition(string id, string worldName)
	{
		m_sId = id;
		m_sWorldName = worldName;
	}

	bool AddPoint(TMWF_MapPoint point)
	{
		if (!point || point.m_sId.IsEmpty() || m_Points.Contains(point.m_sId)) return false;
		m_Points.Insert(point.m_sId, point);
		return true;
	}
}
