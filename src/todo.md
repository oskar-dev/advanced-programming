1. /detect/upload
  - save img to some folder
  - db table to store img metadata
  - post to rabbit the pointer to img metadata in db
2. Consumers
  1. File Handling 
    - FILE: check if play load is path or pointer to table
      - if path copy img to internal img storage and make entry to db metadata
      - if pointer just use the already known metadata
    - URL: downlaod file to internal img storage and extract metadata
    - UPLOAD: save the file data to internal storage and extract metadata
  2. Run anlyse
    - Store resuts in db table
    - Store image with box markings in separate folder
3. Some task life cycle check

