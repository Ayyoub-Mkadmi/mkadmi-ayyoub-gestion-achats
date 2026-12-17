codeunit 50102 "SP Register Web Service"
{
    Subtype = Install;
    trigger OnInstallAppPerDatabase()
    var
        Service: Record "Tenant Web Service";
    begin
        if Service.Get(Service."Object Type"::Page,'SPRequests') then begin
            Service.TestField("Object ID",50100);
            Service.TestField(Published,true);
            exit;
        end;
        Service.Init;
        Service."Object Type" := Service."Object Type"::Page;
        Service."Service Name" := 'SPRequests';
        Service.Validate("Object ID",50100);
        Service.Published := true;
        Service.Insert(true);
    end;
}
