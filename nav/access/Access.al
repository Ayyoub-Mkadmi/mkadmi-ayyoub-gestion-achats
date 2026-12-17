codeunit 50104 "SP Access Check"
{
    trigger OnRun()
    var
        Actor: Record "SP Actor";
    begin
        Actor.Get(UserId);
        Actor.TestField(Enabled,true);
        Message('SmartProcure: %1',Actor.Profile);
    end;
}
