class TMWF_PlayerSessionService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<int, ref TMWF_PlayerSession> m_SessionsByPlayerId = new map<int, ref TMWF_PlayerSession>();
	protected ref map<string, int> m_PlayerIdByIdentity = new map<string, int>();

	override string GetId()
	{
		return "PlayerSessions";
	}

	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		TMWF_EventService events = m_Context.GetEvents();
		if (!events)
			return false;

		events.GetOnPlayerConnected().Insert(OnPlayerConnected);
		events.GetOnPlayerRegistered().Insert(OnPlayerRegistered);
		events.GetOnPlayerDisconnected().Insert(OnPlayerDisconnected);
		events.GetOnPlayerSpawned().Insert(OnPlayerSpawned);
		TMWF_Log.Info("PLAYERS", "Player session service initialized");
		return true;
	}

	override void Shutdown()
	{
		if (m_Context)
		{
			TMWF_EventService events = m_Context.GetEvents();
			if (events)
			{
				events.GetOnPlayerConnected().Remove(OnPlayerConnected);
				events.GetOnPlayerRegistered().Remove(OnPlayerRegistered);
				events.GetOnPlayerDisconnected().Remove(OnPlayerDisconnected);
				events.GetOnPlayerSpawned().Remove(OnPlayerSpawned);
			}
		}

		m_SessionsByPlayerId.Clear();
		m_PlayerIdByIdentity.Clear();
		m_Context = null;
	}

	TMWF_PlayerSession GetByPlayerId(int playerId)
	{
		return m_SessionsByPlayerId.Get(playerId);
	}

	TMWF_PlayerSession GetByIdentity(string identityId)
	{
		if (identityId.IsEmpty())
			return null;

		int playerId = m_PlayerIdByIdentity.Get(identityId);
		if (playerId == 0)
			return null;

		return m_SessionsByPlayerId.Get(playerId);
	}

	protected TMWF_PlayerSession EnsureSession(int playerId)
	{
		TMWF_PlayerSession session = m_SessionsByPlayerId.Get(playerId);
		if (session)
			return session;

		session = new TMWF_PlayerSession(playerId);
		m_SessionsByPlayerId.Insert(playerId, session);
		return session;
	}

	protected void OnPlayerConnected(int playerId)
	{
		TMWF_PlayerSession session = EnsureSession(playerId);
		session.MarkConnected();
		TMWF_Log.Debug("PLAYERS", "Player connected: " + playerId.ToString());
	}

	protected void OnPlayerRegistered(int playerId)
	{
		PlayerManager playerManager = GetGame().GetPlayerManager();
		if (!playerManager)
			return;

		string playerName = playerManager.GetPlayerName(playerId);
		PlatformKind platformKind = playerManager.GetPlatformKind(playerId);
		string identityId;
		if (!Replication.IsRunning() || Replication.IsServer())
		{
			BackendApi backend = GetGame().GetBackendApi();
			if (backend)
				identityId = backend.GetPlayerIdentityId(playerId);
		}

		RplIdentity rplIdentity = RplIdentity.Invalid();
		PlayerController controller = playerManager.GetPlayerController(playerId);
		if (controller)
			rplIdentity = controller.GetRplIdentity();

		TMWF_PlayerSession session;
		if (!identityId.IsEmpty())
		{
			int previousPlayerId = m_PlayerIdByIdentity.Get(identityId);
			if (previousPlayerId != 0 && previousPlayerId != playerId)
			{
				session = m_SessionsByPlayerId.Get(previousPlayerId);
				if (session)
				{
					m_SessionsByPlayerId.Remove(previousPlayerId);
					session.RebindPlayerId(playerId);
					m_SessionsByPlayerId.Set(playerId, session);
				}
			}
		}

		if (!session)
			session = EnsureSession(playerId);

		session.MarkRegistered(playerName, identityId, platformKind, rplIdentity);
		if (!identityId.IsEmpty())
			m_PlayerIdByIdentity.Set(identityId, playerId);

		TMWF_Log.Debug("PLAYERS", "Player registered: " + playerId.ToString() + " " + playerName);
	}

	protected void OnPlayerDisconnected(int playerId, KickCauseCode cause, int timeout)
	{
		TMWF_PlayerSession session = m_SessionsByPlayerId.Get(playerId);
		if (!session)
			return;

		session.MarkDisconnected();
		TMWF_NetworkService network = m_Context.GetNetworkService();
		if (network)
			network.ForgetIdentity(session.GetRplIdentity());

		TMWF_Log.Debug("PLAYERS", "Player disconnected: " + playerId.ToString());
	}

	protected void OnPlayerSpawned(int playerId, IEntity controlledEntity)
	{
		TMWF_PlayerSession session = EnsureSession(playerId);
		session.SetControlledEntity(controlledEntity);
	}
}
