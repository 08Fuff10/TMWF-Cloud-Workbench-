class TMWF_GameModeBridgeService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected SCR_BaseGameMode m_GameMode;

	override string GetId()
	{
		return "GameModeBridge";
	}

	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		m_GameMode = SCR_BaseGameMode.Cast(GetGame().GetGameMode());
		if (!m_GameMode)
		{
			TMWF_Log.Error("GAMEMODE", "TMWF currently requires a game mode derived from SCR_BaseGameMode");
			return false;
		}

		m_GameMode.GetOnPlayerConnected().Insert(OnPlayerConnected);
		m_GameMode.GetOnPlayerRegistered().Insert(OnPlayerRegistered);
		m_GameMode.GetOnPlayerDisconnected().Insert(OnPlayerDisconnected);
		m_GameMode.GetOnPlayerSpawned().Insert(OnPlayerSpawned);
		m_GameMode.GetOnPlayerKilled().Insert(OnPlayerKilled);

		SeedExistingPlayers();
		TMWF_Log.Info("GAMEMODE", "GameMode bridge initialized");
		return true;
	}

	override void Shutdown()
	{
		if (m_GameMode)
		{
			m_GameMode.GetOnPlayerConnected().Remove(OnPlayerConnected);
			m_GameMode.GetOnPlayerRegistered().Remove(OnPlayerRegistered);
			m_GameMode.GetOnPlayerDisconnected().Remove(OnPlayerDisconnected);
			m_GameMode.GetOnPlayerSpawned().Remove(OnPlayerSpawned);
			m_GameMode.GetOnPlayerKilled().Remove(OnPlayerKilled);
		}

		m_GameMode = null;
		m_Context = null;
	}

	protected void OnPlayerConnected(int playerId)
	{
		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishPlayerConnected(playerId);
	}

	protected void OnPlayerRegistered(int playerId)
	{
		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishPlayerRegistered(playerId);
	}

	protected void OnPlayerDisconnected(int playerId, KickCauseCode cause, int timeout)
	{
		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishPlayerDisconnected(playerId, cause, timeout);
	}

	protected void OnPlayerSpawned(int playerId, IEntity controlledEntity)
	{
		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishPlayerSpawned(playerId, controlledEntity);
	}

	protected void OnPlayerKilled(SCR_InstigatorContextData data)
	{
		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.PublishPlayerKilled(data);
	}

	protected void SeedExistingPlayers()
	{
		PlayerManager playerManager = GetGame().GetPlayerManager();
		if (!playerManager)
			return;

		array<int> players = {};
		playerManager.GetPlayers(players);
		foreach (int playerId : players)
		{
			OnPlayerConnected(playerId);
			OnPlayerRegistered(playerId);

			IEntity controlledEntity = playerManager.GetPlayerControlledEntity(playerId);
			if (controlledEntity)
				OnPlayerSpawned(playerId, controlledEntity);
		}
	}
}
