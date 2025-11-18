# LEGACY UTILITY SCRIPT - NOT PRIMARY LOGIC
# This PowerShell script is maintained for reference and legacy compatibility.
# Primary logic has been migrated to wbl_core.rules.CityNameRenameRule.
# Use the wbl_core Python library for new implementations.

# Define the path to the working directory
$workingDir = "E:\working"

# Generate 995 unique city names
$cityNames = @(
    "Aberdeen", "Abilene", "Acapulco", "Adelaide", "Akron", "Albuquerque", "Alexandria", "Allentown", "Amarillo", "Anaheim",
    "Anchorage", "Ann Arbor", "Antioch", "Arlington", "Arvada", "Asheville", "Athens", "Atlanta", "Augusta", "Aurora",
    "Austin", "Bakersfield", "Baltimore", "Baton Rouge", "Beaumont", "Bellevue", "Bend", "Bentonville", "Berkeley", "Billings",
    "Birmingham", "Bismarck", "Boise", "Bolingbrook", "Boston", "Boulder", "Bremerton", "Bridgeport", "Bristol", "Brownsville",
    "Buffalo", "Burbank", "Burlington", "Cairns", "Calgary", "Cambridge", "Cape Coral", "Carlsbad", "Cary", "Cedar Rapids",
    "Centennial", "Champaign", "Chandler", "Charleston", "Charlotte", "Chattanooga", "Chesapeake", "Chicago", "Chula Vista",
    "Cincinnati", "Clarksville", "Clearwater", "Cleveland", "Coeur d'Alene", "Colorado Springs", "Columbia", "Columbus",
    "Concord", "Coral Springs", "Corona", "Corpus Christi", "Costa Mesa", "Dallas", "Davenport", "Dayton", "Decatur",
    "Denver", "Des Moines", "Detroit", "Duluth", "Durham", "Eagan", "Edinburgh", "Edmonton", "El Monte", "El Paso",
    "Elizabeth", "Elk Grove", "Erie", "Escondido", "Eugene", "Evansville", "Everett", "Fairfield", "Fargo", "Fayetteville",
    "Flint", "Fontana", "Fort Collins", "Fort Lauderdale", "Fort Myers", "Fort Wayne", "Fort Worth", "Franklin", "Fremont",
    "Fresno", "Frisco", "Fullerton", "Gainesville", "Garden Grove", "Garland", "Gary", "Gastonia", "Gilbert", "Glendale",
    "Grand Prairie", "Grand Rapids", "Greensboro", "Greenville", "Gresham", "Gulfport", "Hialeah", "Hicksville", "High Point",
    "Hillsboro", "Hollywood", "Honolulu", "Houston", "Huntington Beach", "Huntsville", "Independence", "Indianapolis",
    "Inglewood", "Irvine", "Irving", "Jackson", "Jacksonville", "Jefferson City", "Jersey City", "Joliet", "Jonesboro",
    "Joplin", "Kalamazoo", "Kanata", "Kansas City", "Killeen", "Knoxville", "Lafayette", "Lakeland", "Lakewood", "Lancaster",
    "Lansing", "Laredo", "Las Cruces", "Las Vegas", "Lawrence", "Lawton", "League City", "Lehigh Acres", "Lexington",
    "Lincoln", "Little Rock", "Livermore", "Lubbock", "Lynchburg", "Macon", "Madison", "Manchester", "Mansfield", "Manteca",
    "Marietta", "Marina", "Marysville", "Mcallen", "McKinney", "Medford", "Melbourne", "Memphis", "Mesa", "Mesquite",
    "Miami", "Miami Gardens", "Milwaukee", "Minneapolis", "Miramar", "Mission Viejo", "Mobile", "Modesto", "Monroe",
    "Montgomery", "Montreal", "Moreno Valley", "Murfreesboro", "Murray", "Nampa", "Naperville", "Nashua", "Nashville",
    "New Haven", "New Orleans", "New York", "Newark", "Newport News", "Norfolk", "Norman", "North Charleston",
    "North Las Vegas", "Oakland", "Oceanside", "Oklahoma City", "Olathe", "Omaha", "Ontario", "Orange", "Orlando",
    "Overland Park", "Oxnard", "Palm Bay", "Palmdale", "Palo Alto", "Pasadena", "Paterson", "Pembroke Pines", "Peoria",
    "Phoenix", "Pittsburgh", "Plano", "Pomona", "Pompano Beach", "Port St. Lucie", "Portland", "Providence", "Provo",
    "Pueblo", "Puyallup", "Raleigh", "Rancho Cucamonga", "Rancho Santa Margarita", "Reading", "Redding", "Redlands",
    "Redmond", "Redwood City", "Reno", "Renton", "Richmond", "Riverside", "Rochester", "Rockford", "Rockville", "Roseville",
    "Round Rock", "Sacramento", "Saint Louis", "Saint Paul", "Saint Petersburg", "Salem", "Salinas", "Salt Lake City",
    "San Antonio", "San Bernardino", "San Diego", "San Francisco", "San Jose", "San Mateo", "San Rafael", "Sandy",
    "Santa Ana", "Santa Barbara", "Santa Clara", "Santa Clarita", "Santa Cruz", "Santa Fe", "Santa Maria", "Santa Rosa",
    "Sarasota", "Saskatoon", "Savannah", "Scottsdale", "Seattle", "Shreveport", "Simi Valley", "Sioux Falls", "South Bend",
    "Spokane", "Springfield", "Stamford", "Sterling Heights", "Stockton", "Sugar Land", "Sunnyvale", "Surprise", "Syracuse",
    "Tacoma", "Tallahassee", "Tampa", "Temecula", "Tempe", "Thousand Oaks", "Toledo", "Topeka", "Torrance", "Trenton",
    "Tucson", "Tulsa", "Tyler", "Utica", "Vallejo", "Vancouver", "Ventura", "Victorville", "Virginia Beach", "Visalia",
    "Waco", "Warren", "Washington", "Waterbury", "Waukegan", "Waukesha", "Wichita", "Wilmington", "Winston-Salem",
    "Winter Haven", "Woodbridge", "Worcester", "Yakima", "Yonkers", "York", "Youngstown", "Yuma", "Zion"
)

# Get all image files in the working directory
$imageFiles = Get-ChildItem -Path $workingDir -File | Where-Object {$_.Extension -match "\.(jpg|jpeg|png|gif|bmp|tiff)$"}

# Shuffle the array of city names
$cityNames = $cityNames | Sort-Object {Get-Random}

# Create directories for each file type
$fileTypes = @("jpg", "jpeg", "png", "gif", "bmp", "tiff")
foreach ($fileType in $fileTypes) {
    $dirPath = Join-Path -Path $workingDir -ChildPath $fileType
    if (!(Test-Path -Path $dirPath)) {
        New-Item -Path $dirPath -ItemType Directory
    }
}

# Loop through each image file and rename it with a unique city name
for ($i = 0; $i -lt $imageFiles.Count; $i++) {
    $file = $imageFiles[$i]
    $newName = $cityNames[$i]
    $newFileName = "$newName" + $file.Extension
    $fileTypeDir = Join-Path -Path $workingDir -ChildPath $file.Extension.TrimStart(".")
    Move-Item -Path $file.FullName -Destination (Join-Path -Path $fileTypeDir -ChildPath $newFileName)
}