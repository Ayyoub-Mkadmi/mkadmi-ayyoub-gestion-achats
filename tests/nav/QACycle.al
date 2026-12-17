codeunit 50105 "SP QA Cycle"
{
    // One-user QA company only. Fixtures are never applied in the main company.
    trigger OnRun()
    var
        R: Record "SP Request";
        H: Record "Purchase Header";
        L: Record "Purchase Line";
        U: Record User;
        Actor: Record "SP Actor";
        Saved: Record "SP Actor";
    begin
        if (CompanyName <> 'SP QA') or (U.Count <> 1) or (UserId = '') then
            Error('Requires an isolated single-user SP QA company.');
        if not R.Get('QA-REFUS') then begin
            Fixture(R,'QA-REFUS');
            R.Reason := 'Budget atelier insuffisant';
            Advance(R,R.Stage::Rejected);
        end;
        R.Get('QA-REFUS');
        R.TestField(Stage,R.Stage::Rejected);
        if not R.Get('QA-ACHAT') then begin
            Fixture(R,'QA-ACHAT');
            Advance(R,R.Stage::Approved);
            Advance(R,R.Stage::Ordered);
            R.TestField(OrderNo);
            Commit;
        end;
        if R.Stage = R.Stage::Completed then exit;
        R.TestField(Stage,R.Stage::Ordered);
        H.Get(H."Document Type"::Order,R.OrderNo);
        H.TestField("Your Reference",R.RequestId);
        L.Get(H."Document Type",H."No.",10000);
        L.TestField("Line Amount",250);
        if L."Quantity Received" = 0 then
            ReceiveOne(R.OrderNo);
        L.Get(H."Document Type",H."No.",10000);
        if L."Quantity Received" = 1 then begin
            Commit;
            ClearLastError;
            if Codeunit.Run(50106,R) then Error('Early completion allowed.');
            if StrPos(GetLastErrorText,'Receipt incomplete') = 0 then
                Error('Unexpected failure: %1',GetLastErrorText);
            ReceiveOne(R.OrderNo);
        end;
        L.Get(H."Document Type",H."No.",10000);
        L.TestField("Quantity Received",2);
        Advance(R,R.Stage::Completed);
    end;

    local procedure Fixture(var R: Record "SP Request"; KeyValue: Code[20])
    begin
        Clear(R);
        R.RequestId := KeyValue;
        R.OwnerId := 'LAB\EMMA';
        R.ManagerId := UserId;
        R.Stage := R.Stage::PendingApproval;
        R.CreatedOn := Today;
        R.DueOn := Today + 2;
        R.Purpose := 'Atelier QA';
        R.ItemNo := '1000';
        R.VendorNo := '10000';
        R.Qty := 2;
        R.UnitCost := 125;
        R.Amount := 250;
        R.Insert(false);
    end;

    local procedure Advance(var R: Record "SP Request"; Target: Integer)
    var
        Old: Record "SP Request";
        Actor: Record "SP Actor";
        Saved: Record "SP Actor";
        Rules: Codeunit "SP Rules";
    begin
        Actor.Get(UserId);
        Saved := Actor;
        if R.Stage = R.Stage::PendingApproval then
            Actor.Profile := Actor.Profile::Manager
        else
            Actor.Profile := Actor.Profile::Buyer;
        Actor.Modify;
        Old := R;
        R.Stage := Target;
        Rules.Change(R,Old);
        R.Modify(false);
        Actor.Get(UserId);
        Actor.Profile := Saved.Profile;
        Actor.Modify;
    end;

    local procedure ReceiveOne(OrderNo: Code[20])
    var
        H: Record "Purchase Header";
        L: Record "Purchase Line";
    begin
        H.Get(H."Document Type"::Order,OrderNo);
        L.Get(H."Document Type",OrderNo,10000);
        L.Validate("Qty. to Receive",1);
        L.Modify(true);
        H.Receive := true;
        H.Invoice := false;
        Codeunit.Run(Codeunit::"Purch.-Post",H);
        Commit;
    end;
}
codeunit 50106 "SP QA Partial Check"
{
    TableNo = "SP Request";
    trigger OnRun()
    var
        Old: Record "SP Request";
        Actor: Record "SP Actor";
        Saved: Record "SP Actor";
        Rules: Codeunit "SP Rules";
        U: Record User;
    begin
        if (CompanyName <> 'SP QA') or (U.Count <> 1) then Error('SP QA only.');
        Rec.TestField(RequestId,'QA-ACHAT');
        Rec.TestField(Stage,Rec.Stage::Ordered);
        Actor.Get(UserId);
        Saved := Actor;
        Actor.Profile := Actor.Profile::Buyer;
        Actor.Modify;
        Old := Rec;
        Rec.Stage := Rec.Stage::Completed;
        Rules.Change(Rec,Old);
        Actor.Get(UserId);
        Actor.Profile := Saved.Profile;
        Actor.Modify;
    end;
}

