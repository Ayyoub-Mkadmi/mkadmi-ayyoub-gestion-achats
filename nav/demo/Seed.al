codeunit 50103 "SP Demo Setup"
{
    Subtype = Install;
    trigger OnInstallAppPerCompany()
    var
        Actor: Record "SP Actor";
        DemoUser: Record User;
    begin
        if CompanyName <> 'CRONUS UK Ltd.' then
            exit;
        if not Actor.IsEmpty then
            exit;
        if DemoUser.Count <> 1 then
            Error('Only for single-user demo databases.');
        DemoUser.FindFirst;
        DemoUser.TestField("User Name");
        Actor.Login := 'LAB\MARC';
        Actor.Profile := Actor.Profile::Manager;
        Actor.Enabled := true;
        Actor.Insert(true);
        Actor.Login := 'LAB\INES';
        Actor.Profile := Actor.Profile::Buyer;
        Actor.Insert(true);
        Actor.Login := DemoUser."User Name";
        Actor.Profile := Actor.Profile::Employee;
        Actor.ManagerId := 'LAB\MARC';
        Actor.Insert(true);
    end;
}
