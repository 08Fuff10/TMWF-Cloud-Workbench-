class TMWF_SpawnPointDefinition
{
	protected string m_Id;
	protected string m_FactionId;
	protected string m_Category;
	protected vector m_Position;
	protected bool m_bEnabled = true;
	protected int m_iTicketCost = 1;

	void TMWF_SpawnPointDefinition(string id, string factionId, vector position, string category = "Base", int ticketCost = 1)
	{ m_Id = id; m_FactionId = factionId; m_Position = position; m_Category = category; m_iTicketCost = ticketCost; }
	string GetId() { return m_Id; }
	string GetFactionId() { return m_FactionId; }
	string GetCategory() { return m_Category; }
	vector GetPosition() { return m_Position; }
	bool IsEnabled() { return m_bEnabled; }
	void SetEnabled(bool enabled) { m_bEnabled = enabled; }
	int GetTicketCost() { return m_iTicketCost; }
}
