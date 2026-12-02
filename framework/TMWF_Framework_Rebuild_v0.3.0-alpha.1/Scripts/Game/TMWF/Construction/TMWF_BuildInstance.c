class TMWF_BuildInstance
{
	protected string m_Id;
	protected string m_DefinitionId;
	protected string m_FactionId;
	protected int m_iOwnerPlayerId;
	protected vector m_Position;
	protected IEntity m_Entity;

	void TMWF_BuildInstance(string id, string definitionId, string factionId, int ownerPlayerId, vector position, IEntity entity = null)
	{ m_Id = id; m_DefinitionId = definitionId; m_FactionId = factionId; m_iOwnerPlayerId = ownerPlayerId; m_Position = position; m_Entity = entity; }
	string GetId() { return m_Id; }
	string GetDefinitionId() { return m_DefinitionId; }
	string GetFactionId() { return m_FactionId; }
	int GetOwnerPlayerId() { return m_iOwnerPlayerId; }
	vector GetPosition() { return m_Position; }
	IEntity GetEntity() { return m_Entity; }
}
