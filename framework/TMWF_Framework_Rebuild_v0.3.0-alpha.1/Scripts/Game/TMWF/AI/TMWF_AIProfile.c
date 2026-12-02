class TMWF_AIProfile
{
	protected string m_Id;
	protected string m_FactionId;
	protected int m_iUnitCost;
	protected string m_Behaviour;
	void TMWF_AIProfile(string id, string factionId, int unitCost = 1, string behaviour = "Patrol") { m_Id = id; m_FactionId = factionId; m_iUnitCost = unitCost; m_Behaviour = behaviour; }
	string GetId() { return m_Id; }
	string GetFactionId() { return m_FactionId; }
	int GetUnitCost() { return m_iUnitCost; }
	string GetBehaviour() { return m_Behaviour; }
}
