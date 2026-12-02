void TMWF_FrameworkStateChangedMethod(TMWF_EFrameworkState previousState, TMWF_EFrameworkState newState);
typedef func TMWF_FrameworkStateChangedMethod;
typedef ScriptInvokerBase<TMWF_FrameworkStateChangedMethod> TMWF_FrameworkStateChangedInvoker;

void TMWF_ModuleStateChangedMethod(string moduleId, TMWF_EModuleState previousState, TMWF_EModuleState newState);
typedef func TMWF_ModuleStateChangedMethod;
typedef ScriptInvokerBase<TMWF_ModuleStateChangedMethod> TMWF_ModuleStateChangedInvoker;

void TMWF_ConfigLoadedMethod(ResourceName resource, bool loadedFromResource);
typedef func TMWF_ConfigLoadedMethod;
typedef ScriptInvokerBase<TMWF_ConfigLoadedMethod> TMWF_ConfigLoadedInvoker;

void TMWF_NetworkHandshakeResultMethod(bool accepted, int serverProtocol);
typedef func TMWF_NetworkHandshakeResultMethod;
typedef ScriptInvokerBase<TMWF_NetworkHandshakeResultMethod> TMWF_NetworkHandshakeResultInvoker;

void TMWF_PlayerConnectedMethod(int playerId);
typedef func TMWF_PlayerConnectedMethod;
typedef ScriptInvokerBase<TMWF_PlayerConnectedMethod> TMWF_PlayerConnectedInvoker;

void TMWF_PlayerRegisteredMethod(int playerId);
typedef func TMWF_PlayerRegisteredMethod;
typedef ScriptInvokerBase<TMWF_PlayerRegisteredMethod> TMWF_PlayerRegisteredInvoker;

void TMWF_PlayerDisconnectedMethod(int playerId, KickCauseCode cause, int timeout);
typedef func TMWF_PlayerDisconnectedMethod;
typedef ScriptInvokerBase<TMWF_PlayerDisconnectedMethod> TMWF_PlayerDisconnectedInvoker;

void TMWF_PlayerSpawnedMethod(int playerId, IEntity controlledEntity);
typedef func TMWF_PlayerSpawnedMethod;
typedef ScriptInvokerBase<TMWF_PlayerSpawnedMethod> TMWF_PlayerSpawnedInvoker;

void TMWF_PlayerKilledMethod(SCR_InstigatorContextData data);
typedef func TMWF_PlayerKilledMethod;
typedef ScriptInvokerBase<TMWF_PlayerKilledMethod> TMWF_PlayerKilledInvoker;

void TMWF_FactionChangedMethod(int playerId, string previousFactionId, string newFactionId);
typedef func TMWF_FactionChangedMethod;
typedef ScriptInvokerBase<TMWF_FactionChangedMethod> TMWF_FactionChangedInvoker;

void TMWF_SquadChangedMethod(int playerId, string previousSquadId, string newSquadId);
typedef func TMWF_SquadChangedMethod;
typedef ScriptInvokerBase<TMWF_SquadChangedMethod> TMWF_SquadChangedInvoker;

void TMWF_RoleChangedMethod(int playerId, string previousRoleId, string newRoleId);
typedef func TMWF_RoleChangedMethod;
typedef ScriptInvokerBase<TMWF_RoleChangedMethod> TMWF_RoleChangedInvoker;

void TMWF_LoadoutChangedMethod(int playerId, string previousLoadoutId, string newLoadoutId);
typedef func TMWF_LoadoutChangedMethod;
typedef ScriptInvokerBase<TMWF_LoadoutChangedMethod> TMWF_LoadoutChangedInvoker;

void TMWF_SpawnPointStateChangedMethod(string spawnPointId, bool enabled);
typedef func TMWF_SpawnPointStateChangedMethod;
typedef ScriptInvokerBase<TMWF_SpawnPointStateChangedMethod> TMWF_SpawnPointStateChangedInvoker;

void TMWF_ObjectiveStateChangedMethod(string objectiveId, TMWF_EObjectiveState previousState, TMWF_EObjectiveState newState);
typedef func TMWF_ObjectiveStateChangedMethod;
typedef ScriptInvokerBase<TMWF_ObjectiveStateChangedMethod> TMWF_ObjectiveStateChangedInvoker;

void TMWF_TerritoryOwnerChangedMethod(string territoryId, string previousFactionId, string newFactionId);
typedef func TMWF_TerritoryOwnerChangedMethod;
typedef ScriptInvokerBase<TMWF_TerritoryOwnerChangedMethod> TMWF_TerritoryOwnerChangedInvoker;

void TMWF_ResourceChangedMethod(string accountId, TMWF_EResourceKind kind, int previousAmount, int newAmount);
typedef func TMWF_ResourceChangedMethod;
typedef ScriptInvokerBase<TMWF_ResourceChangedMethod> TMWF_ResourceChangedInvoker;

void TMWF_ConstructionChangedMethod(string instanceId, bool created);
typedef func TMWF_ConstructionChangedMethod;
typedef ScriptInvokerBase<TMWF_ConstructionChangedMethod> TMWF_ConstructionChangedInvoker;

void TMWF_VehicleTrackedMethod(string instanceId, bool tracked);
typedef func TMWF_VehicleTrackedMethod;
typedef ScriptInvokerBase<TMWF_VehicleTrackedMethod> TMWF_VehicleTrackedInvoker;

void TMWF_AIGroupTrackedMethod(string groupId, bool tracked);
typedef func TMWF_AIGroupTrackedMethod;
typedef ScriptInvokerBase<TMWF_AIGroupTrackedMethod> TMWF_AIGroupTrackedInvoker;

void TMWF_DirectorEventMethod(string eventId, bool active);
typedef func TMWF_DirectorEventMethod;
typedef ScriptInvokerBase<TMWF_DirectorEventMethod> TMWF_DirectorEventInvoker;

void TMWF_MedicalStateChangedMethod(int playerId, TMWF_EMedicalState state);
typedef func TMWF_MedicalStateChangedMethod;
typedef ScriptInvokerBase<TMWF_MedicalStateChangedMethod> TMWF_MedicalStateChangedInvoker;

void TMWF_ProgressionChangedMethod(int playerId, int xp, int rankIndex);
typedef func TMWF_ProgressionChangedMethod;
typedef ScriptInvokerBase<TMWF_ProgressionChangedMethod> TMWF_ProgressionChangedInvoker;

void TMWF_PersistenceDirtyMethod(string domain);
typedef func TMWF_PersistenceDirtyMethod;
typedef ScriptInvokerBase<TMWF_PersistenceDirtyMethod> TMWF_PersistenceDirtyInvoker;

void TMWF_AdminRoleChangedMethod(string identityId, string roleId);
typedef func TMWF_AdminRoleChangedMethod;
typedef ScriptInvokerBase<TMWF_AdminRoleChangedMethod> TMWF_AdminRoleChangedInvoker;

void TMWF_AntiGriefActionMethod(int playerId, TMWF_EAntiGriefAction action, int score);
typedef func TMWF_AntiGriefActionMethod;
typedef ScriptInvokerBase<TMWF_AntiGriefActionMethod> TMWF_AntiGriefActionInvoker;

void TMWF_MapActivatedMethod(string mapId);
typedef func TMWF_MapActivatedMethod;
typedef ScriptInvokerBase<TMWF_MapActivatedMethod> TMWF_MapActivatedInvoker;

void TMWF_ContentPackChangedMethod(string packId, bool enabled);
typedef func TMWF_ContentPackChangedMethod;
typedef ScriptInvokerBase<TMWF_ContentPackChangedMethod> TMWF_ContentPackChangedInvoker;

void TMWF_NotificationQueuedMethod(int playerId, string localizationKey);
typedef func TMWF_NotificationQueuedMethod;
typedef ScriptInvokerBase<TMWF_NotificationQueuedMethod> TMWF_NotificationQueuedInvoker;

class TMWF_EventService : TMWF_Service
{
	protected ref TMWF_FrameworkStateChangedInvoker m_OnFrameworkStateChanged;
	protected ref TMWF_ModuleStateChangedInvoker m_OnModuleStateChanged;
	protected ref TMWF_ConfigLoadedInvoker m_OnConfigLoaded;
	protected ref TMWF_NetworkHandshakeResultInvoker m_OnNetworkHandshakeResult;
	protected ref TMWF_PlayerConnectedInvoker m_OnPlayerConnected;
	protected ref TMWF_PlayerRegisteredInvoker m_OnPlayerRegistered;
	protected ref TMWF_PlayerDisconnectedInvoker m_OnPlayerDisconnected;
	protected ref TMWF_PlayerSpawnedInvoker m_OnPlayerSpawned;
	protected ref TMWF_PlayerKilledInvoker m_OnPlayerKilled;
	protected ref TMWF_FactionChangedInvoker m_OnFactionChanged;
	protected ref TMWF_SquadChangedInvoker m_OnSquadChanged;
	protected ref TMWF_RoleChangedInvoker m_OnRoleChanged;
	protected ref TMWF_LoadoutChangedInvoker m_OnLoadoutChanged;
	protected ref TMWF_SpawnPointStateChangedInvoker m_OnSpawnPointStateChanged;
	protected ref TMWF_ObjectiveStateChangedInvoker m_OnObjectiveStateChanged;
	protected ref TMWF_TerritoryOwnerChangedInvoker m_OnTerritoryOwnerChanged;
	protected ref TMWF_ResourceChangedInvoker m_OnResourceChanged;
	protected ref TMWF_ConstructionChangedInvoker m_OnConstructionChanged;
	protected ref TMWF_VehicleTrackedInvoker m_OnVehicleTracked;
	protected ref TMWF_AIGroupTrackedInvoker m_OnAIGroupTracked;
	protected ref TMWF_DirectorEventInvoker m_OnDirectorEvent;
	protected ref TMWF_MedicalStateChangedInvoker m_OnMedicalStateChanged;
	protected ref TMWF_ProgressionChangedInvoker m_OnProgressionChanged;
	protected ref TMWF_PersistenceDirtyInvoker m_OnPersistenceDirty;
	protected ref TMWF_AdminRoleChangedInvoker m_OnAdminRoleChanged;
	protected ref TMWF_AntiGriefActionInvoker m_OnAntiGriefAction;
	protected ref TMWF_MapActivatedInvoker m_OnMapActivated;
	protected ref TMWF_ContentPackChangedInvoker m_OnContentPackChanged;
	protected ref TMWF_NotificationQueuedInvoker m_OnNotificationQueued;

	override string GetId() { return "Events"; }

	TMWF_FrameworkStateChangedInvoker GetOnFrameworkStateChanged() { if (!m_OnFrameworkStateChanged) m_OnFrameworkStateChanged = new TMWF_FrameworkStateChangedInvoker(); return m_OnFrameworkStateChanged; }
	TMWF_ModuleStateChangedInvoker GetOnModuleStateChanged() { if (!m_OnModuleStateChanged) m_OnModuleStateChanged = new TMWF_ModuleStateChangedInvoker(); return m_OnModuleStateChanged; }
	TMWF_ConfigLoadedInvoker GetOnConfigLoaded() { if (!m_OnConfigLoaded) m_OnConfigLoaded = new TMWF_ConfigLoadedInvoker(); return m_OnConfigLoaded; }
	TMWF_NetworkHandshakeResultInvoker GetOnNetworkHandshakeResult() { if (!m_OnNetworkHandshakeResult) m_OnNetworkHandshakeResult = new TMWF_NetworkHandshakeResultInvoker(); return m_OnNetworkHandshakeResult; }
	TMWF_PlayerConnectedInvoker GetOnPlayerConnected() { if (!m_OnPlayerConnected) m_OnPlayerConnected = new TMWF_PlayerConnectedInvoker(); return m_OnPlayerConnected; }
	TMWF_PlayerRegisteredInvoker GetOnPlayerRegistered() { if (!m_OnPlayerRegistered) m_OnPlayerRegistered = new TMWF_PlayerRegisteredInvoker(); return m_OnPlayerRegistered; }
	TMWF_PlayerDisconnectedInvoker GetOnPlayerDisconnected() { if (!m_OnPlayerDisconnected) m_OnPlayerDisconnected = new TMWF_PlayerDisconnectedInvoker(); return m_OnPlayerDisconnected; }
	TMWF_PlayerSpawnedInvoker GetOnPlayerSpawned() { if (!m_OnPlayerSpawned) m_OnPlayerSpawned = new TMWF_PlayerSpawnedInvoker(); return m_OnPlayerSpawned; }
	TMWF_PlayerKilledInvoker GetOnPlayerKilled() { if (!m_OnPlayerKilled) m_OnPlayerKilled = new TMWF_PlayerKilledInvoker(); return m_OnPlayerKilled; }
	TMWF_FactionChangedInvoker GetOnFactionChanged() { if (!m_OnFactionChanged) m_OnFactionChanged = new TMWF_FactionChangedInvoker(); return m_OnFactionChanged; }
	TMWF_SquadChangedInvoker GetOnSquadChanged() { if (!m_OnSquadChanged) m_OnSquadChanged = new TMWF_SquadChangedInvoker(); return m_OnSquadChanged; }
	TMWF_RoleChangedInvoker GetOnRoleChanged() { if (!m_OnRoleChanged) m_OnRoleChanged = new TMWF_RoleChangedInvoker(); return m_OnRoleChanged; }
	TMWF_LoadoutChangedInvoker GetOnLoadoutChanged() { if (!m_OnLoadoutChanged) m_OnLoadoutChanged = new TMWF_LoadoutChangedInvoker(); return m_OnLoadoutChanged; }
	TMWF_SpawnPointStateChangedInvoker GetOnSpawnPointStateChanged() { if (!m_OnSpawnPointStateChanged) m_OnSpawnPointStateChanged = new TMWF_SpawnPointStateChangedInvoker(); return m_OnSpawnPointStateChanged; }
	TMWF_ObjectiveStateChangedInvoker GetOnObjectiveStateChanged() { if (!m_OnObjectiveStateChanged) m_OnObjectiveStateChanged = new TMWF_ObjectiveStateChangedInvoker(); return m_OnObjectiveStateChanged; }
	TMWF_TerritoryOwnerChangedInvoker GetOnTerritoryOwnerChanged() { if (!m_OnTerritoryOwnerChanged) m_OnTerritoryOwnerChanged = new TMWF_TerritoryOwnerChangedInvoker(); return m_OnTerritoryOwnerChanged; }
	TMWF_ResourceChangedInvoker GetOnResourceChanged() { if (!m_OnResourceChanged) m_OnResourceChanged = new TMWF_ResourceChangedInvoker(); return m_OnResourceChanged; }
	TMWF_ConstructionChangedInvoker GetOnConstructionChanged() { if (!m_OnConstructionChanged) m_OnConstructionChanged = new TMWF_ConstructionChangedInvoker(); return m_OnConstructionChanged; }
	TMWF_VehicleTrackedInvoker GetOnVehicleTracked() { if (!m_OnVehicleTracked) m_OnVehicleTracked = new TMWF_VehicleTrackedInvoker(); return m_OnVehicleTracked; }
	TMWF_AIGroupTrackedInvoker GetOnAIGroupTracked() { if (!m_OnAIGroupTracked) m_OnAIGroupTracked = new TMWF_AIGroupTrackedInvoker(); return m_OnAIGroupTracked; }
	TMWF_DirectorEventInvoker GetOnDirectorEvent() { if (!m_OnDirectorEvent) m_OnDirectorEvent = new TMWF_DirectorEventInvoker(); return m_OnDirectorEvent; }
	TMWF_MedicalStateChangedInvoker GetOnMedicalStateChanged() { if (!m_OnMedicalStateChanged) m_OnMedicalStateChanged = new TMWF_MedicalStateChangedInvoker(); return m_OnMedicalStateChanged; }
	TMWF_ProgressionChangedInvoker GetOnProgressionChanged() { if (!m_OnProgressionChanged) m_OnProgressionChanged = new TMWF_ProgressionChangedInvoker(); return m_OnProgressionChanged; }
	TMWF_PersistenceDirtyInvoker GetOnPersistenceDirty() { if (!m_OnPersistenceDirty) m_OnPersistenceDirty = new TMWF_PersistenceDirtyInvoker(); return m_OnPersistenceDirty; }
	TMWF_AdminRoleChangedInvoker GetOnAdminRoleChanged() { if (!m_OnAdminRoleChanged) m_OnAdminRoleChanged = new TMWF_AdminRoleChangedInvoker(); return m_OnAdminRoleChanged; }
	TMWF_AntiGriefActionInvoker GetOnAntiGriefAction() { if (!m_OnAntiGriefAction) m_OnAntiGriefAction = new TMWF_AntiGriefActionInvoker(); return m_OnAntiGriefAction; }
	TMWF_MapActivatedInvoker GetOnMapActivated() { if (!m_OnMapActivated) m_OnMapActivated = new TMWF_MapActivatedInvoker(); return m_OnMapActivated; }
	TMWF_ContentPackChangedInvoker GetOnContentPackChanged() { if (!m_OnContentPackChanged) m_OnContentPackChanged = new TMWF_ContentPackChangedInvoker(); return m_OnContentPackChanged; }
	TMWF_NotificationQueuedInvoker GetOnNotificationQueued() { if (!m_OnNotificationQueued) m_OnNotificationQueued = new TMWF_NotificationQueuedInvoker(); return m_OnNotificationQueued; }

	void PublishFrameworkStateChanged(TMWF_EFrameworkState a, TMWF_EFrameworkState b) { if (m_OnFrameworkStateChanged) m_OnFrameworkStateChanged.Invoke(a, b); }
	void PublishModuleStateChanged(string id, TMWF_EModuleState a, TMWF_EModuleState b) { if (m_OnModuleStateChanged) m_OnModuleStateChanged.Invoke(id, a, b); }
	void PublishConfigLoaded(ResourceName resource, bool loaded) { if (m_OnConfigLoaded) m_OnConfigLoaded.Invoke(resource, loaded); }
	void PublishNetworkHandshakeResult(bool accepted, int protocol) { if (m_OnNetworkHandshakeResult) m_OnNetworkHandshakeResult.Invoke(accepted, protocol); }
	void PublishPlayerConnected(int playerId) { if (m_OnPlayerConnected) m_OnPlayerConnected.Invoke(playerId); }
	void PublishPlayerRegistered(int playerId) { if (m_OnPlayerRegistered) m_OnPlayerRegistered.Invoke(playerId); }
	void PublishPlayerDisconnected(int playerId, KickCauseCode cause, int timeout) { if (m_OnPlayerDisconnected) m_OnPlayerDisconnected.Invoke(playerId, cause, timeout); }
	void PublishPlayerSpawned(int playerId, IEntity entity) { if (m_OnPlayerSpawned) m_OnPlayerSpawned.Invoke(playerId, entity); }
	void PublishPlayerKilled(SCR_InstigatorContextData data) { if (m_OnPlayerKilled) m_OnPlayerKilled.Invoke(data); }
	void PublishFactionChanged(int playerId, string a, string b) { if (m_OnFactionChanged) m_OnFactionChanged.Invoke(playerId, a, b); }
	void PublishSquadChanged(int playerId, string a, string b) { if (m_OnSquadChanged) m_OnSquadChanged.Invoke(playerId, a, b); }
	void PublishRoleChanged(int playerId, string a, string b) { if (m_OnRoleChanged) m_OnRoleChanged.Invoke(playerId, a, b); }
	void PublishLoadoutChanged(int playerId, string a, string b) { if (m_OnLoadoutChanged) m_OnLoadoutChanged.Invoke(playerId, a, b); }
	void PublishSpawnPointStateChanged(string id, bool enabled) { if (m_OnSpawnPointStateChanged) m_OnSpawnPointStateChanged.Invoke(id, enabled); }
	void PublishObjectiveStateChanged(string id, TMWF_EObjectiveState a, TMWF_EObjectiveState b) { if (m_OnObjectiveStateChanged) m_OnObjectiveStateChanged.Invoke(id, a, b); }
	void PublishTerritoryOwnerChanged(string id, string a, string b) { if (m_OnTerritoryOwnerChanged) m_OnTerritoryOwnerChanged.Invoke(id, a, b); }
	void PublishResourceChanged(string accountId, TMWF_EResourceKind kind, int a, int b) { if (m_OnResourceChanged) m_OnResourceChanged.Invoke(accountId, kind, a, b); }
	void PublishConstructionChanged(string id, bool created) { if (m_OnConstructionChanged) m_OnConstructionChanged.Invoke(id, created); }
	void PublishVehicleTracked(string id, bool tracked) { if (m_OnVehicleTracked) m_OnVehicleTracked.Invoke(id, tracked); }
	void PublishAIGroupTracked(string id, bool tracked) { if (m_OnAIGroupTracked) m_OnAIGroupTracked.Invoke(id, tracked); }
	void PublishDirectorEvent(string id, bool active) { if (m_OnDirectorEvent) m_OnDirectorEvent.Invoke(id, active); }
	void PublishMedicalStateChanged(int playerId, TMWF_EMedicalState state) { if (m_OnMedicalStateChanged) m_OnMedicalStateChanged.Invoke(playerId, state); }
	void PublishProgressionChanged(int playerId, int xp, int rankIndex) { if (m_OnProgressionChanged) m_OnProgressionChanged.Invoke(playerId, xp, rankIndex); }
	void PublishPersistenceDirty(string domain) { if (m_OnPersistenceDirty) m_OnPersistenceDirty.Invoke(domain); }
	void PublishAdminRoleChanged(string identityId, string roleId) { if (m_OnAdminRoleChanged) m_OnAdminRoleChanged.Invoke(identityId, roleId); }
	void PublishAntiGriefAction(int playerId, TMWF_EAntiGriefAction action, int score) { if (m_OnAntiGriefAction) m_OnAntiGriefAction.Invoke(playerId, action, score); }
	void PublishMapActivated(string mapId) { if (m_OnMapActivated) m_OnMapActivated.Invoke(mapId); }
	void PublishContentPackChanged(string packId, bool enabled) { if (m_OnContentPackChanged) m_OnContentPackChanged.Invoke(packId, enabled); }
	void PublishNotificationQueued(int playerId, string key) { if (m_OnNotificationQueued) m_OnNotificationQueued.Invoke(playerId, key); }

	override void Shutdown()
	{
		m_OnFrameworkStateChanged = null; m_OnModuleStateChanged = null; m_OnConfigLoaded = null; m_OnNetworkHandshakeResult = null;
		m_OnPlayerConnected = null; m_OnPlayerRegistered = null; m_OnPlayerDisconnected = null; m_OnPlayerSpawned = null; m_OnPlayerKilled = null;
		m_OnFactionChanged = null; m_OnSquadChanged = null; m_OnRoleChanged = null; m_OnLoadoutChanged = null;
		m_OnSpawnPointStateChanged = null; m_OnObjectiveStateChanged = null; m_OnTerritoryOwnerChanged = null; m_OnResourceChanged = null;
		m_OnConstructionChanged = null; m_OnVehicleTracked = null; m_OnAIGroupTracked = null; m_OnDirectorEvent = null;
		m_OnMedicalStateChanged = null; m_OnProgressionChanged = null; m_OnPersistenceDirty = null; m_OnAdminRoleChanged = null;
		m_OnAntiGriefAction = null; m_OnMapActivated = null; m_OnContentPackChanged = null; m_OnNotificationQueued = null;
	}
}
