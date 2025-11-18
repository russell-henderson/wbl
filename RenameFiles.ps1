# LEGACY UTILITY SCRIPT - NOT PRIMARY LOGIC
# This PowerShell script is maintained for reference and legacy compatibility.
# Primary logic has been migrated to wbl_core.rules.PersonNameRenameRule.
# Use the wbl_core Python library for new implementations.

# Define the path to the folder containing the files to rename
$folderPath = "E:\_women\imageye"

# Define an array of 200 female names (more than the number of files)
$femaleNames = @(
    "Emily", "Sarah", "Jessica", "Jennifer", "Amanda", "Elizabeth", "Taylor", "Kayla", "Morgan", "Hannah",
    "Madison", "Samantha", "Abigail", "Olivia", "Mia", "Isabella", "Sophia", "Charlotte", "Amelia", "Harper",
    "Evelyn", "Ava", "Lily", "Chloe", "Nora", "Riley", "Zoey", "Aria", "Layla", "Aubrey",
    "Gabriella", "Julia", "Hailey", "Paige", "Savannah", "Brooklyn", "Sydney", "Jasmine", "Danielle", "Brianna",
    "Lauren", "Mackenzie", "Jordan", "Taylor", "Kaylee", "Sierra", "Kaitlyn", "Haley", "Ashley", "Alexis",
    "Bailey", "Megan", "Jade", "London", "Leslie", "Kelsey", "Shelby", "Christine", "Erin", "Heather",
    "Stephanie", "Nicole", "Rebecca", "Michelle", "Alicia", "Tiffany", "Andrea", "Sara", "Kimberly", "Elizabeth",
    "Caitlin", "Brittany", "Chelsea", "Marissa", "Kathryn", "Molly", "Jenna", "Leah", "Caroline", "Natalie",
    "Jacqueline", "Cassandra", "Holly", "Melissa", "Amy", "Shannon", "Stacy", "Lindsay", "Kristen", "Rachael",
    "Diana", "Vanessa", "Angela", "Heidi", "Julie", "Tina", "Lisa", "Pamela", "Donna", "Sandra",
    "Karen", "Sharon", "Susan", "Patricia", "Deborah", "Linda", "Margaret", "Joan", "Elizabeth", "Barbara",
    "Mary", "Jennifer", "Jessica", "Amanda", "Sarah", "Emily", "Taylor", "Kayla", "Morgan", "Hannah",
    "Madison", "Samantha", "Abigail", "Olivia", "Mia", "Isabella", "Sophia", "Charlotte", "Amelia", "Harper",
    "Evelyn", "Ava", "Lily", "Chloe", "Nora", "Riley", "Zoey", "Aria", "Layla", "Aubrey",
    "Gabriella", "Julia", "Hailey", "Butter", "Paige", "Savannah", "Brooklyn", "Sydney", "Jasmine", "Danielle", "Brianna",
    "Lauren", "Mackenzie", "Jordan", "Taylor", "Kaylee", "Sierra", "Kaitlyn", "Haley", "Ashley", "Alexis", "Dicksucker"
)

# Get all files in the specified folder
$files = Get-ChildItem -Path $folderPath -File

# Shuffle the array of female names
$femaleNames = $femaleNames | Sort-Object {Get-Random}

# Loop through each file and rename it with a unique female name
for ($i = 0; $i -lt $files.Count; $i++) {
    $newName = $femaleNames[$i]
    $newFileName = "$newName" + $files[$i].Extension
    Rename-Item -Path $files[$i].FullName -NewName $newFileName
}