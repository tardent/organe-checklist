# organe-checklist
Individual Tardoc Organ Checklist Creator.

Creates a database-file using a .xlsx file that gets converted to a database.

There is an updated version using csv-files (at github.com/tardent/Tardoc) but due to Windows contraints I have reverted to this old program. 
The new version is much more pythonic, will update this version also as I go along.


HOW TO USE:
1. edit the organe_items.xlsx to your liking

2. run eigener_status.py when using for the first time or after you update the .xlsx file

3. run organe_mehrere.py to get it running.

It is very important that organe_items.xlsx is formatted correctly. There are 2 sheets: 'items' and 'organs'
To add an organ, add it in the 'organs' table with its corresponding abbreviation 'kuerzel'. Make sure that you don't have the same kuerzel for multiple organs.
Then add the new organ to your 'items' list, number it and write your text. 



Planned updates
- clean up code, more pythonic synthax
  
- Add a sheet protection for the xlsx so that no user input error is possible (1. check for multiple uses of kuerzel, 2. make sure numbering is correct)
  
- add a .exe package for the average user
