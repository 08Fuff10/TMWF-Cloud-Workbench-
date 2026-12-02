[ComponentEditorProps(category: "TMWF/Network", description: "Player-owned RPC bridge for TMWF")]
class TMWF_PlayerNetworkComponentClass : ScriptComponentClass
{
}

class TMWF_PlayerNetworkComponent : ScriptComponent
{
	protected RplComponent m_RplComponent;

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		m_RplComponent = SCR_EntityHelper.GetEntityRplComponent(owner);
		if (!m_RplComponent)
			TMWF_Log.Error("NETWORK", "TMWF_PlayerNetworkComponent requires an RplComponent in its replicated hierarchy");
	}

	bool CanSendToAuthority()
	{
		if (!m_RplComponent)
			return false;

		if (!Replication.IsRunning())
			return true;

		return m_RplComponent.IsOwner();
	}

	void RequestHandshake()
	{
		if (!Replication.IsRunning())
		{
			PublishHandshakeResult(true, TMWF_Version.NETWORK_PROTOCOL);
			return;
		}

		if (!CanSendToAuthority())
		{
			TMWF_Log.Warning("NETWORK", "Handshake request ignored on a non-owned proxy");
			return;
		}

		Rpc(RpcAsk_Handshake, TMWF_Version.NETWORK_PROTOCOL);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_Handshake(int clientProtocol)
	{
		if (!m_RplComponent || m_RplComponent.IsProxy())
			return;

		RplIdentity ownerIdentity = Replication.FindOwner(m_RplComponent.Id());
		TMWF_NetworkService network = TMWF_Runtime.GetNetworkService();
		if (!network)
		{
			TMWF_Log.Error("NETWORK", "Handshake received before network service was available");
			Rpc(RpcDo_HandshakeResult, false, TMWF_Version.NETWORK_PROTOCOL);
			return;
		}

		if (!network.AllowRequest(ownerIdentity))
		{
			Rpc(RpcDo_HandshakeResult, false, network.GetProtocolVersion());
			return;
		}

		bool accepted = network.IsProtocolCompatible(clientProtocol);
		if (!accepted)
			TMWF_Log.Warning("NETWORK", "Rejected client with incompatible TMWF network protocol");

		Rpc(RpcDo_HandshakeResult, accepted, network.GetProtocolVersion());
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_HandshakeResult(bool accepted, int serverProtocol)
	{
		PublishHandshakeResult(accepted, serverProtocol);
	}

	protected void PublishHandshakeResult(bool accepted, int serverProtocol)
	{
		TMWF_FrameworkContext context = TMWF_Runtime.GetContext();
		if (context)
		{
			TMWF_EventService events = context.GetEvents();
			if (events)
				events.PublishNetworkHandshakeResult(accepted, serverProtocol);
		}

		if (accepted)
			TMWF_Log.Info("NETWORK", "Network protocol handshake accepted");
		else
			TMWF_Log.Warning("NETWORK", "Network protocol handshake rejected; server protocol " + serverProtocol.ToString());
	}
}
