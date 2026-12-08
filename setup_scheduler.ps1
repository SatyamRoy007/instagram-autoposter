# Registers 8 staggered daily Windows Task Scheduler runs for Instagram (@ideleo007)
# Local backup to GitHub Actions 24/7 Cloud Auto-Poster.

$PythonExe = "C:\Users\Satyam\AppData\Local\Python\bin\python.exe"
$ProjectDir = "C:\Users\Satyam\.gemini\antigravity\scratch\instagram-poster"
$ScriptPath = Join-Path $ProjectDir "publish_to_instagram.py"

# Remove legacy 2-slot tasks if present
Unregister-ScheduledTask -TaskName "InstagramAutoPoster_Morning" -Confirm:$false -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "InstagramAutoPoster_Evening" -Confirm:$false -ErrorAction SilentlyContinue

$Slots = @(
    @{ Num = 1; Time = "09:00AM"; Label = "Carousel_Morning" },
    @{ Num = 2; Time = "11:00AM"; Label = "Quote_Morning" },
    @{ Num = 3; Time = "01:00PM"; Label = "Meme_Afternoon" },
    @{ Num = 4; Time = "03:00PM"; Label = "Aesthetic_Afternoon" },
    @{ Num = 5; Time = "05:30PM"; Label = "Carousel_Evening" },
    @{ Num = 6; Time = "07:00PM"; Label = "Quote_Evening" },
    @{ Num = 7; Time = "08:30PM"; Label = "Meme_Night" },
    @{ Num = 8; Time = "10:00PM"; Label = "Aesthetic_Night" }
)

foreach ($s in $Slots) {
    $TaskName = "InstagramAutoPoster_Slot$($s.Num)_$($s.Label)"
    $Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$ScriptPath`" --slot $($s.Num)" -WorkingDirectory $ProjectDir
    $Trigger = New-ScheduledTaskTrigger -Daily -At $s.Time
    Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Description "Instagram @ideleo007 Slot $($s.Num) ($($s.Time))" -Force | Out-Null
}

Write-Host "Registered 8 staggered daily Instagram tasks (09:00 AM to 10:00 PM IST)."
Get-ScheduledTask -TaskName "InstagramAutoPoster_Slot*" | Format-Table TaskName, State -AutoSize
