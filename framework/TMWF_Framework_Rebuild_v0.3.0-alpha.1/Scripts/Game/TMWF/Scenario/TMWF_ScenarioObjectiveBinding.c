class TMWF_ScenarioObjectiveBinding
{
	string m_sObjectiveId;
	vector m_vPosition;
	float m_fRadius;

	void TMWF_ScenarioObjectiveBinding(string objectiveId, vector position, float radius)
	{
		m_sObjectiveId = objectiveId;
		m_vPosition = position;
		m_fRadius = radius;
	}
}
