Attribute VB_Name = "MainStart"
Sub Main()
    Dim Result As Long
    m_nDevIndex = 0
    m_nTimeDIV = 1
    Result = dsoOpenDevice(m_nDevIndex)
    If Result = 1 Then
        Result = dsoChooseDevice(m_nDevIndex, 0)
        Result = dsoSetTimeDIV(m_nDevIndex, m_nTimeDIV)
    End If
    
    MainForm.Show
End Sub
