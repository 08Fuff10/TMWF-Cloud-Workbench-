class TMWF_PlayerSession
{
	protected int m_iPlayerId;
	protected string m_sIdentityId;
	protected string m_sPlayerName;
	protected PlatformKind m_ePlatformKind;
	protected RplIdentity m_RplIdentity;
	protected bool m_bConnected;
	protected bool m_bRegistered;
	protected IEntity m_ControlledEntity;
	protected int m_iConnectedTick;

	void TMWF_PlayerSession(int playerId)
	{
		m_iPlayerId = playerId;
		m_RplIdentity = RplIdentity.Invalid();
		m_bConnected = true;
		m_iConnectedTick = System.GetTickCount();
	}

	int GetPlayerId()
	{
		return m_iPlayerId;
	}

	string GetIdentityId()
	{
		return m_sIdentityId;
	}

	string GetPlayerName()
	{
		return m_sPlayerName;
	}

	PlatformKind GetPlatformKind()
	{
		return m_ePlatformKind;
	}

	RplIdentity GetRplIdentity()
	{
		return m_RplIdentity;
	}

	bool IsConnected()
	{
		return m_bConnected;
	}

	bool IsRegistered()
	{
		return m_bRegistered;
	}

	IEntity GetControlledEntity()
	{
		return m_ControlledEntity;
	}

	int GetConnectedTick()
	{
		return m_iConnectedTick;
	}

	void RebindPlayerId(int playerId)
	{
		m_iPlayerId = playerId;
		m_bConnected = true;
		m_iConnectedTick = System.GetTickCount();
	}

	void MarkConnected()
	{
		m_bConnected = true;
		m_iConnectedTick = System.GetTickCount();
	}

	void MarkRegistered(string playerName, string identityId, PlatformKind platformKind, RplIdentity rplIdentity)
	{
		m_sPlayerName = playerName;
		m_sIdentityId = identityId;
		m_ePlatformKind = platformKind;
		m_RplIdentity = rplIdentity;
		m_bRegistered = true;
		m_bConnected = true;
	}

	void MarkDisconnected()
	{
		m_bConnected = false;
		m_ControlledEntity = null;
	}

	void SetControlledEntity(IEntity entity)
	{
		m_ControlledEntity = entity;
	}
}
