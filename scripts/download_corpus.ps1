# Downloads the interview-prep corpus into data/corpus
New-Item -ItemType Directory -Force -Path data\corpus | Out-Null

$ostep = "https://pages.cs.wisc.edu/~remzi/OSTEP"
foreach ($f in "cpu-sched","cpu-sched-mlfq","vm-paging","threads-intro","threads-locks","threads-bugs") {
    curl.exe -L -o "data\corpus\os_$f.pdf" "$ostep/$f.pdf"
}

$dsa = "https://jeffe.cs.illinois.edu/teaching/algorithms/book"
foreach ($f in "01-recursion","03-dynprog") {
    curl.exe -L -o "data\corpus\dsa_$f.pdf" "$dsa/$f.pdf"
}

$dbms = "https://15445.courses.cs.cmu.edu/fall2017/notes"
foreach ($f in "05-notes-normalforms","09-notes-trees","16-notes-concurrencycontrol","17-notes-twophaselocking") {
    curl.exe -L -o "data\corpus\dbms_$f.pdf" "$dbms/$f.pdf"
}

curl.exe -L -o "data\corpus\net_cnp3.pdf" "https://www.saylor.org/site/wp-content/uploads/2012/02/Computer-Networking-Principles-Bonaventure-1-30-31-OTC1.pdf"