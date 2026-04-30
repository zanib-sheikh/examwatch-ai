INSERT INTO students (name, roll_no, class_section) VALUES
('Zanib Zubair', '302-221129', 'BSSE 7th B'),
('Mahnoor Rafique', '302-221130', 'BSSE 7th B'),
('Ali Student', '302-221131', 'BSSE 7th B'),
('Sara Student', '302-221132', 'BSSE 7th B');

INSERT INTO seats (seat_id, room_id, x1, y1, x2, y2, student_roll_no) VALUES
('A1', 'ROOM-101', 80, 120, 300, 300, '302-221129'),
('A2', 'ROOM-101', 340, 120, 560, 300, '302-221130'),
('B1', 'ROOM-101', 80, 340, 300, 560, '302-221131'),
('B2', 'ROOM-101', 340, 340, 560, 560, '302-221132');
