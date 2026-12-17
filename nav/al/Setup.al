codeunit 50101 "SP Setup"
{
    Subtype = Install;
    trigger OnInstallAppPerCompany()
    var
        Series: Record "No. Series";
        SeriesLine: Record "No. Series Line";
    begin
        if CompanyName <> 'CRONUS UK Ltd.' then
            exit;
        if Series.Get('SP-REQ') then
            exit;
        Series.Init;
        Series.Code := 'SP-REQ';
        Series.Description := 'SmartProcure requests';
        Series."Default Nos." := true;
        Series.Insert(true);
        SeriesLine.Init;
        SeriesLine."Series Code" := Series.Code;
        SeriesLine."Line No." := 10000;
        SeriesLine.Validate("Starting No.",'DA000001');
        SeriesLine.Validate("Ending No.",'DA999999');
        SeriesLine."Increment-by No." := 1;
        SeriesLine.Open := true;
        SeriesLine.Insert(true);
    end;
}
