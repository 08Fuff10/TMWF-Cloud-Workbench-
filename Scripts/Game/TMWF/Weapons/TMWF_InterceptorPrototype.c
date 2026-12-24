// MEY Interceptor prototype metadata.
// This helper does not implement firing, reloading or magazine simulation.
// Those systems must be configured and tested in Enfusion Workbench.
class TMWF_InterceptorPrototype
{
    static string GetDisplayName()
    {
        return "MEY Interceptor 120 lb";
    }

    static string GetPrototypeVersion()
    {
        return "0.1";
    }

    static int GetPlannedMagazineCapacity()
    {
        return 5;
    }
}
