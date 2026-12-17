table 50100 "SP Request"
{
    fields
    {
        field(1; RequestId; Code[20]) {  }
        field(2; OwnerId; Code[50]) {  }
        field(3; ManagerId; Code[50]) {  }
        field(4; VendorNo; Code[20]) { TableRelation=Vendor; }
        field(5; ItemNo; Code[20]) { TableRelation=Item; }
        field(6; Qty; Decimal) {  }
        field(7; UnitCost; Decimal) {  }
        field(8; Amount; Decimal) {  }
        field(9; Purpose; Text[100]) {  }
        field(10; Stage; Option) { OptionMembers=Draft,PendingApproval,Approved,Rejected,Ordered,Completed; }
        field(11; Reason; Text[100]) {  }
        field(12; CreatedOn; Date) {  }
        field(13; DueOn; Date) {  }
        field(14; OrderNo; Code[20]) {  }
    }
    keys { key(PK; RequestId) { Clustered=true; } }
    trigger OnInsert()
    begin
        Rules.Initialise(Rec);
    end;
    trigger OnModify()
    begin
        Rules.Change(Rec,xRec);
    end;
    trigger OnDelete()
    begin
        Rules.CheckOwner(Rec);
    end;
    trigger OnRename()
    begin
        Error('Immutable key.');
    end;
    var Rules: Codeunit "SP Rules";
}

page 50100 "SP Requests"
{
    PageType=List;
    SourceTable="SP Request";
    DelayedInsert=true;
    layout
    {
        area(content)
        {
            repeater(Rows)
            {
                field(RequestId; RequestId) { ApplicationArea = All; Editable=false; }
                field(OwnerId; OwnerId) { ApplicationArea = All; Editable=false; }
                field(ManagerId; ManagerId) { ApplicationArea = All; Editable=false; }
                field(VendorNo; VendorNo) { ApplicationArea = All;  }
                field(ItemNo; ItemNo) { ApplicationArea = All;  }
                field(Qty; Qty) { ApplicationArea = All;  }
                field(UnitCost; UnitCost) { ApplicationArea = All;  }
                field(Amount; Amount) { ApplicationArea = All; Editable=false; }
                field(Purpose; Purpose) { ApplicationArea = All;  }
                field(Stage; Stage) { ApplicationArea = All;  }
                field(Reason; Reason) { ApplicationArea = All;  }
                field(CreatedOn; CreatedOn) { ApplicationArea = All; Editable=false; }
                field(DueOn; DueOn) { ApplicationArea = All; Editable=false; }
                field(OrderNo; OrderNo) { ApplicationArea = All; Editable=false; }
            }
        }
    }
}

table 50101 "SP Actor"
{
    fields
    {
        field(1; Login; Code[50]) {  }
        field(2; Profile; Option) { OptionMembers=Employee,Manager,Buyer; }
        field(3; ManagerId; Code[50]) {  }
        field(4; Enabled; Boolean) {  }
    }
    keys { key(PK; Login) { Clustered=true; } }

}

page 50101 "SP Actors"
{
    PageType=List;
    SourceTable="SP Actor";
    DelayedInsert=true;
    layout
    {
        area(content)
        {
            repeater(Rows)
            {
                field(Login; Login) { ApplicationArea = All;  }
                field(Profile; Profile) { ApplicationArea = All;  }
                field(ManagerId; ManagerId) { ApplicationArea = All;  }
                field(Enabled; Enabled) { ApplicationArea = All;  }
            }
        }
    }
}

codeunit 50100 "SP Rules"
{
    PROCEDURE Initialise(VAR R : Record "SP Request")
    VAR
      Series : Codeunit NoSeriesManagement;
      U : Record "SP Actor";
    BEGIN
      U.GET(USERID);
      U.TESTFIELD(Enabled,TRUE);
      U.TESTFIELD(Profile,U.Profile::Employee);
      U.TESTFIELD(ManagerId);
      R.RequestId := Series.GetNextNo('SP-REQ',WORKDATE,TRUE);
      R.OwnerId := USERID;
      R.ManagerId := U.ManagerId;
      U.GET(R.ManagerId);
      U.TESTFIELD(Enabled,TRUE);
      U.TESTFIELD(Profile,U.Profile::Manager);
      R.CreatedOn := TODAY;
      R.TESTFIELD(Stage,R.Stage::Draft);
      R.TESTFIELD(OrderNo,'');
      R.TESTFIELD(Reason,'');
      R.TESTFIELD(DueOn,0D);
      IF (R.Qty < 0) OR (R.UnitCost < 0) THEN ERROR('Negative value.');
      R.Amount := ROUND(R.Qty * R.UnitCost,0.01);
    END;
    
    PROCEDURE CheckOwner(R : Record "SP Request")
    VAR
      U : Record "SP Actor";
    BEGIN
      U.GET(USERID);
      U.TESTFIELD(Enabled,TRUE);
      U.TESTFIELD(Profile,U.Profile::Employee);
      R.TESTFIELD(OwnerId,USERID);
      R.TESTFIELD(Stage,R.Stage::Draft);
    END;
    
    PROCEDURE Change(VAR R : Record "SP Request";Old : Record "SP Request")
    VAR
      U : Record "SP Actor";
      V : Record Vendor;
      I : Record Item;
    BEGIN
      U.GET(USERID);
      U.TESTFIELD(Enabled,TRUE);
      R.TESTFIELD(RequestId,Old.RequestId);
      R.TESTFIELD(OwnerId,Old.OwnerId);
      R.TESTFIELD(ManagerId,Old.ManagerId);
      R.TESTFIELD(CreatedOn,Old.CreatedOn);
      R.TESTFIELD(OrderNo,Old.OrderNo);
      R.TESTFIELD(DueOn,Old.DueOn);
      R.TESTFIELD(Amount,Old.Amount);
      IF Old.Stage <> R.Stage::PendingApproval THEN
        R.TESTFIELD(Reason,Old.Reason);
      IF Old.Stage <> R.Stage::Draft THEN BEGIN
        R.TESTFIELD(ItemNo,Old.ItemNo);
        R.TESTFIELD(VendorNo,Old.VendorNo);
        R.TESTFIELD(Qty,Old.Qty);
        R.TESTFIELD(UnitCost,Old.UnitCost);
        R.TESTFIELD(Purpose,Old.Purpose);
      END;
      CASE Old.Stage OF
        R.Stage::Draft:
          BEGIN
            CheckOwner(Old);
            IF (R.Qty < 0) OR (R.UnitCost < 0) THEN ERROR('Negative value.');
            R.Amount := ROUND(R.Qty * R.UnitCost,0.01);
            IF R.Stage = R.Stage::Draft THEN EXIT;
            R.TESTFIELD(Stage,R.Stage::PendingApproval);
            R.TESTFIELD(Purpose);
            R.TESTFIELD(Amount);
            I.GET(R.ItemNo);
            I.TESTFIELD(Blocked,FALSE);
            V.GET(R.VendorNo);
            V.TESTFIELD(Blocked,V.Blocked::" ");
            V.TESTFIELD("Currency Code",'');
            R.DueOn := TODAY + 2;
          END;
        R.Stage::PendingApproval:
          BEGIN
            U.TESTFIELD(Profile,U.Profile::Manager);
            R.TESTFIELD(ManagerId,USERID);
            IF R.OwnerId = USERID THEN ERROR('Self approval denied.');
            IF R.Stage = R.Stage::Rejected THEN R.TESTFIELD(Reason)
            ELSE R.TESTFIELD(Stage,R.Stage::Approved);
          END;
        R.Stage::Approved:
          BEGIN
            U.TESTFIELD(Profile,U.Profile::Buyer);
            R.TESTFIELD(Stage,R.Stage::Ordered);
            MakeOrder(R);
          END;
        R.Stage::Ordered:
          BEGIN
            U.TESTFIELD(Profile,U.Profile::Buyer);
            R.TESTFIELD(Stage,R.Stage::Completed);
            CheckReceipt(R);
          END;
        ELSE ERROR('Closed request.');
      END;
    END;
    
    LOCAL PROCEDURE MakeOrder(VAR R : Record "SP Request")
    VAR
      H : Record "Purchase Header";
      L : Record "Purchase Line";
    BEGIN
      H.INIT;
      H."Document Type" := H."Document Type"::Order;
      H.INSERT(TRUE);
      H.VALIDATE("Buy-from Vendor No.",R.VendorNo);
      H.TESTFIELD("Currency Code",'');
      H.VALIDATE("Prices Including VAT",FALSE);
      H."Your Reference" := R.RequestId;
      H.MODIFY(TRUE);
      L.INIT;
      L."Document Type" := H."Document Type";
      L."Document No." := H."No.";
      L."Line No." := 10000;
      L.INSERT(TRUE);
      L.VALIDATE(Type,L.Type::Item);
      L.VALIDATE("No.",R.ItemNo);
      L.VALIDATE(Quantity,R.Qty);
      L.VALIDATE("Direct Unit Cost",R.UnitCost);
      L.VALIDATE("Line Discount %",0);
      L.TESTFIELD("Line Amount",R.Amount);
      L.MODIFY(TRUE);
      R.OrderNo := H."No.";
    END;
    
    LOCAL PROCEDURE CheckReceipt(R : Record "SP Request")
    VAR
      Receipt : Record "Purch. Rcpt. Line";
    BEGIN
      R.TESTFIELD(OrderNo);
      Receipt.SETRANGE("Order No.",R.OrderNo);
      Receipt.SETRANGE("Order Line No.",10000);
      Receipt.SETRANGE(Type,Receipt.Type::Item);
      Receipt.SETRANGE("No.",R.ItemNo);
      Receipt.CALCSUMS(Quantity);
      IF Receipt.Quantity < R.Qty THEN ERROR('Receipt incomplete.');
    END;
    
}

report 50100 "SP Approval Backlog"
{
    ProcessingOnly=true;
    dataset
    {
        dataitem(Request; "SP Request")
        {
            DataItemTableView=where(Stage=const(PendingApproval));
            RequestFilterFields=ManagerId,DueOn;
            trigger OnAfterGetRecord()
            begin
                CountPending += 1;
                Exposure += Amount;
                if DueOn < Today then Late += 1;
            end;
        }
    }
    trigger OnPostReport()
    begin
        Message('Pending: %1 | Overdue: %2 | Total LCY: %3',CountPending,Late,Exposure);
    end;
    var
        CountPending: Integer;
        Late: Integer;
        Exposure: Decimal;
}