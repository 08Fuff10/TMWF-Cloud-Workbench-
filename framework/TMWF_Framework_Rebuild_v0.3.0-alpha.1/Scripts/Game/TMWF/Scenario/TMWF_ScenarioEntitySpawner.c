class TMWF_ScenarioEntitySpawner
{
	static IEntity Spawn(string entityId, ResourceName resourceName, vector position, vector angles, out string reason)
	{
		reason = string.Empty;
		if (resourceName == ResourceName.Empty)
		{
			reason = "ENTITY resource name is empty: " + entityId;
			return null;
		}

		Resource resource = Resource.Load(resourceName);
		if (!resource || !resource.IsValid())
		{
			reason = "Unable to load ENTITY resource: " + resourceName;
			return null;
		}

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector yawPitchRoll = Vector(angles[1], angles[0], angles[2]);
		Math3D.AnglesToMatrix(yawPitchRoll, params.Transform);
		params.Transform[3] = position;

		IEntity entity = GetGame().SpawnEntityPrefab(resource, GetGame().GetWorld(), params);
		if (!entity)
		{
			reason = "Engine failed to spawn ENTITY resource: " + resourceName;
			return null;
		}
		if (!entityId.IsEmpty())
			entity.SetName(entityId);
		return entity;
	}
}
