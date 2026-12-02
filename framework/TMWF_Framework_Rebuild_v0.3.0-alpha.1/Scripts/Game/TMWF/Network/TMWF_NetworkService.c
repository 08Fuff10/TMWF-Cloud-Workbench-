class TMWF_NetworkService : TMWF_Service
{
	protected TMWF_FrameworkContext m_Context;
	protected ref map<int, ref TMWF_RpcRateState> m_RateStates = new map<int, ref TMWF_RpcRateState>();
	protected int m_iRateLimitPerSecond = 12;
	protected int m_iBurstLimit = 24;

	override string GetId()
	{
		return "Network";
	}

	override bool Initialize(TMWF_FrameworkContext context)
	{
		m_Context = context;
		if (!RefreshLimits())
			return false;

		TMWF_EventService events = m_Context.GetEvents();
		if (events)
			events.GetOnConfigLoaded().Insert(OnConfigLoaded);

		TMWF_Log.Info("NETWORK", "Network service initialized");
		return true;
	}

	override void Shutdown()
	{
		if (m_Context)
		{
			TMWF_EventService events = m_Context.GetEvents();
			if (events)
				events.GetOnConfigLoaded().Remove(OnConfigLoaded);
		}

		m_RateStates.Clear();
		m_Context = null;
	}

	int GetProtocolVersion()
	{
		return TMWF_Version.NETWORK_PROTOCOL;
	}

	bool IsProtocolCompatible(int remoteProtocol)
	{
		return remoteProtocol == TMWF_Version.NETWORK_PROTOCOL;
	}

	bool AllowRequest(RplIdentity identity)
	{
		if (!identity.IsValid())
		{
			TMWF_Log.Warning("NETWORK", "Rejected RPC with invalid owner identity");
			return false;
		}

		int key = identity;
		int now = System.GetTickCount();
		TMWF_RpcRateState state = m_RateStates.Get(key);
		if (!state)
		{
			state = new TMWF_RpcRateState(m_iBurstLimit, now);
			m_RateStates.Insert(key, state);
		}

		int elapsedMs = now - state.m_iLastTick;
		if (elapsedMs < 0)
		{
			state.m_fTokens = m_iBurstLimit;
			state.m_iLastTick = now;
		}
		else if (elapsedMs > 0)
		{
			float replenished = state.m_fTokens + (elapsedMs / 1000.0) * m_iRateLimitPerSecond;
			if (replenished > m_iBurstLimit)
				replenished = m_iBurstLimit;

			state.m_fTokens = replenished;
			state.m_iLastTick = now;
		}

		if (state.m_fTokens < 1.0)
		{
			TMWF_Log.Warning("NETWORK", "RPC rate limit exceeded for replication identity " + key.ToString());
			return false;
		}

		state.m_fTokens -= 1.0;
		return true;
	}

	void ForgetIdentity(RplIdentity identity)
	{
		if (!identity.IsValid())
			return;

		int key = identity;
		m_RateStates.Remove(key);
	}

	protected void OnConfigLoaded(ResourceName resource, bool loadedFromResource)
	{
		RefreshLimits();
		m_RateStates.Clear();
	}

	protected bool RefreshLimits()
	{
		if (!m_Context)
			return false;

		TMWF_FrameworkConfig config = m_Context.GetConfig();
		if (!config)
		{
			TMWF_Log.Error("NETWORK", "Cannot initialize network limits without framework config");
			return false;
		}

		m_iRateLimitPerSecond = config.m_iRpcRateLimitPerSecond;
		m_iBurstLimit = config.m_iRpcBurstLimit;
		return true;
	}
}
