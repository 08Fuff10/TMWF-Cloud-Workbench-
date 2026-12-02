class TMWF_VehicleRecord
{
	protected string m_Id;
	protected string m_DefinitionId;
	protected string m_FactionId;
	protected int m_iOwnerPlayerId;
	protected int m_iCreatedTick;
	protected int m_iLastOccupiedTick;
	protected IEntity m_Entity;

	void TMWF_VehicleRecord(string id, string definitionId, string factionId, int ownerPlayerId, IEntity entity)
	{ m_Id = id; m_DefinitionId = definitionId; m_FactionId = factionId; m_iOwnerPlayerId = ownerPlayerId; m_Entity = entity; m_iCreatedTick = System.GetTickCount(); m_iLastOccupiedTick = m_iCreatedTick; }
	string GetId() { return m_Id; }
	string GetDefinitionId() { return m_DefinitionId; }
	string GetFactionId() { return m_FactionId; }
	int GetOwnerPlayerId() { return m_iOwnerPlayerId; }
	IEntity GetEntity() { return m_Entity; }
	int GetCreatedTick() { return m_iCreatedTick; }
	int GetLastOccupiedTick() { return m_iLastOccupiedTick; }
	void MarkOccupied() { m_iLastOccupiedTick = System.GetTickCount(); }
}
