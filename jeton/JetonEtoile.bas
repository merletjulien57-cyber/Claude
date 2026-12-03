Attribute VB_Name = "JetonEtoile"
'======================================================================
' JetonEtoile - Macro SolidWorks (VBA)
' Construit un jeton / medaille dore de type "rose des vents" :
'   - une etoile a 8 branches (4 longues + 4 courtes)
'   - un disque central
'   - deux dômes (avers / revers) obtenus par une seule revolution
'   - une lettre en relief sur le dôme
'
' Toutes les cotes sont pilotees par les constantes ci-dessous (en mm).
' Les fonctions sont nommees, donc modifiables ensuite dans l'arbre.
'======================================================================
Option Explicit

' ----------------------- PARAMETRES (mm) -----------------------------
Const R_POINTE_LONGUE As Double = 20#   ' rayon des 4 branches principales
Const R_POINTE_COURTE As Double = 17.5  ' rayon des 4 branches secondaires
Const R_CREUX         As Double = 11#   ' rayon des creux entre branches
Const EP_ETOILE       As Double = 3#    ' epaisseur de l'etoile
Const R_DISQUE        As Double = 14.5  ' rayon du disque central
Const EP_DISQUE       As Double = 5#    ' epaisseur du disque central
Const R_DOME          As Double = 12#   ' rayon de base du dôme
Const H_DOME          As Double = 4#    ' fleche du dôme (hauteur bombee)
Const LETTRE          As String = "F"   ' lettre en relief
Const H_LETTRE        As Double = 13#   ' hauteur de la lettre
Const EP_LETTRE       As Double = 1.5   ' relief de la lettre au sommet
Const POLICE          As String = "Arial"
Const CONGE_ETOILE    As Double = 0.5   ' conge sur les aretes de l'etoile (0 = aucun)
' ---------------------------------------------------------------------

Const MM As Double = 0.001              ' SolidWorks travaille en metres
Const PI As Double = 3.14159265358979

Dim swApp   As Object
Dim swModel As Object
Dim swSkMgr As Object
Dim swFeatMgr As Object

Sub main()

    Dim i As Integer, ang As Double, r As Double
    Dim xPrev As Double, yPrev As Double, x As Double, y As Double
    Dim swFeat As Object, swSeg As Object, swText As Object, swFmt As Object
    Dim zc As Double, rc As Double

    Set swApp = Application.SldWorks
    Set swModel = swApp.NewDocument(swApp.GetUserPreferenceStringValue(9), 0, 0, 0)
    If swModel Is Nothing Then
        MsgBox "Impossible de creer une piece (modele de document introuvable)."
        Exit Sub
    End If
    Set swSkMgr = swModel.SketchManager
    Set swFeatMgr = swModel.FeatureManager
    swModel.SetUserPreferenceIntegerValue 7, 0   ' unites = MMGS

    '==================================================================
    ' 1. ETOILE 8 BRANCHES  (esquisse sur le plan de face, XY)
    '==================================================================
    swModel.Extension.SelectByID2 "Front Plane@" & TitreSansExt(), "PLANE", 0, 0, 0, False, 0, Nothing, 0
    If swModel.SelectionManager.GetSelectedObjectCount2(-1) = 0 Then
        swModel.Extension.SelectByID2 "Plan de face", "PLANE", 0, 0, 0, False, 0, Nothing, 0
    End If
    swSkMgr.InsertSketch True

    xPrev = RayonEtoile(0) * MM: yPrev = 0
    For i = 1 To 16
        ang = i * (2 * PI / 16)
        r = RayonEtoile(i)
        x = r * Cos(ang) * MM
        y = r * Sin(ang) * MM
        swSkMgr.CreateLine xPrev, yPrev, 0, x, y, 0
        xPrev = x: yPrev = y
    Next i

    swSkMgr.InsertSketch True
    Set swFeat = swModel.FeatureByPositionReverse(0)
    swFeat.Select2 False, 0
    Set swFeat = swFeatMgr.FeatureExtrusion3(True, False, False, _
        6, 0, EP_ETOILE * MM, 0, False, False, False, False, _
        0, 0, False, False, False, False, True, True, True, 0, 0, False)
    If Not swFeat Is Nothing Then swFeat.Name = "Etoile"

    '==================================================================
    ' 2. DISQUE CENTRAL
    '==================================================================
    swModel.ClearSelection2 True
    SelectPlan "Front Plane", "Plan de face"
    swSkMgr.InsertSketch True
    swSkMgr.CreateCircleByRadius 0, 0, 0, R_DISQUE * MM
    swSkMgr.InsertSketch True
    Set swFeat = swModel.FeatureByPositionReverse(0)
    swFeat.Select2 False, 0
    Set swFeat = swFeatMgr.FeatureExtrusion3(True, False, False, _
        6, 0, EP_DISQUE * MM, 0, False, False, False, False, _
        0, 0, False, False, False, False, True, True, True, 0, 0, False)
    If Not swFeat Is Nothing Then swFeat.Name = "Disque"

    '==================================================================
    ' 3. DOMES AVANT + ARRIERE (une seule revolution symetrique)
    '    Esquisse sur le plan de dessus : X = rayon, Y = axe du jeton
    '==================================================================
    ' centre de l'arc passant par (R_DOME ; EP_DISQUE/2) et (0 ; EP_DISQUE/2 + H_DOME)
    zc = (EP_DISQUE / 2) + H_DOME / 2 - (R_DOME * R_DOME) / (2 * H_DOME)
    rc = (EP_DISQUE / 2 + H_DOME) - zc              ' rayon de l'arc

    swModel.ClearSelection2 True
    SelectPlan "Top Plane", "Plan de dessus"
    swSkMgr.InsertSketch True
    Set swSeg = swSkMgr.CreateCenterLine(0, -(EP_DISQUE + H_DOME) * MM, 0, 0, (EP_DISQUE + H_DOME) * MM, 0)
    swSkMgr.CreateLine 0, (EP_DISQUE / 2 + H_DOME) * MM, 0, 0, -(EP_DISQUE / 2 + H_DOME) * MM, 0
    swSkMgr.CreateLine R_DOME * MM, (EP_DISQUE / 2) * MM, 0, R_DOME * MM, -(EP_DISQUE / 2) * MM, 0
    swSkMgr.CreateArc 0, zc * MM, 0, _
                      R_DOME * MM, (EP_DISQUE / 2) * MM, 0, _
                      0, (EP_DISQUE / 2 + H_DOME) * MM, 0, 1
    swSkMgr.CreateArc 0, -zc * MM, 0, _
                      0, -(EP_DISQUE / 2 + H_DOME) * MM, 0, _
                      R_DOME * MM, -(EP_DISQUE / 2) * MM, 0, 1
    swSkMgr.InsertSketch True
    swModel.ClearSelection2 True
    swSeg.Select4 False, Nothing
    Set swFeat = swFeatMgr.FeatureRevolve2(True, True, False, False, False, False, _
        0, 0, 2 * PI, 0, False, False, 0, 0, 0, 0, 0, True, True, True)
    If Not swFeat Is Nothing Then swFeat.Name = "Domes"

    '==================================================================
    ' 4. LETTRE EN RELIEF  (plan decale a l'interieur du dôme)
    '==================================================================
    swModel.ClearSelection2 True
    SelectPlan "Front Plane", "Plan de face"
    Set swFeat = swFeatMgr.InsertRefPlane(8, (EP_DISQUE / 2 + H_DOME - EP_LETTRE - 1) * MM, 0, 0, 0, 0)
    If Not swFeat Is Nothing Then swFeat.Name = "Plan lettre"

    swSkMgr.InsertSketch True
    Set swText = swSkMgr.InsertSketchText(0, 0, 0, LETTRE, 1, 0, 0, 100, 100, 100)
    If Not swText Is Nothing Then
        Set swFmt = swText.GetTextFormat
        swFmt.TypeFaceName = POLICE
        swFmt.Bold = True
        swFmt.CharHeight = H_LETTRE * MM
        swText.SetTextFormat False, swFmt
    End If
    swSkMgr.InsertSketch True
    Set swFeat = swModel.FeatureByPositionReverse(0)
    swFeat.Select2 False, 0
    Set swFeat = swFeatMgr.FeatureExtrusion3(True, False, False, _
        0, 0, (EP_LETTRE + 1.5) * MM, 0, False, False, False, False, _
        0, 0, False, False, False, False, True, True, True, 0, 0, False)
    If Not swFeat Is Nothing Then swFeat.Name = "Lettre"

    '==================================================================
    ' 5. FINITIONS
    '==================================================================
    swModel.ViewZoomtofit2
    swModel.ClearSelection2 True
    swModel.EditRebuild3

    MsgBox "Jeton genere." & vbCrLf & vbCrLf & _
           "Diametre hors tout : " & (2 * R_POINTE_LONGUE) & " mm" & vbCrLf & _
           "Epaisseur hors tout : " & (EP_DISQUE + 2 * H_DOME) & " mm" & vbCrLf & vbCrLf & _
           "Etape manuelle conseillee : ajouter un conge de " & CONGE_ETOILE & _
           " mm sur les aretes vives de l'etoile et du disque."

End Sub

'--- rayon du sommet n de l'etoile (16 sommets) ------------------------
Private Function RayonEtoile(ByVal i As Integer) As Double
    Dim k As Integer
    k = i Mod 16
    If (k Mod 2) = 1 Then
        RayonEtoile = R_CREUX              ' creux
    ElseIf (k Mod 4) = 0 Then
        RayonEtoile = R_POINTE_LONGUE      ' branche principale
    Else
        RayonEtoile = R_POINTE_COURTE      ' branche secondaire
    End If
End Function

'--- selection d'un plan, version anglaise ou francaise ----------------
Private Sub SelectPlan(ByVal nomEN As String, ByVal nomFR As String)
    swModel.Extension.SelectByID2 nomEN, "PLANE", 0, 0, 0, False, 0, Nothing, 0
    If swModel.SelectionManager.GetSelectedObjectCount2(-1) = 0 Then
        swModel.Extension.SelectByID2 nomFR, "PLANE", 0, 0, 0, False, 0, Nothing, 0
    End If
End Sub

Private Function TitreSansExt() As String
    TitreSansExt = swModel.GetTitle
End Function
