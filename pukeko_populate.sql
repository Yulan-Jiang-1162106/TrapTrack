-- 1. Users
INSERT INTO Users 
(user_id,username,email,password_hash,role,first_name,last_name,phone,emergency_contact,active)
VALUES

-- Admins
(1,'alice','amet.consectetuer.adipiscing@google.net','$2b$12$kIfkP.MBM5os2mEGhRil.ezqYlOadiHyenZpePSM6RVILHbsKNMyO','Admin',
'Alice','Smith','0211234567','Bob Smith 0219999999',TRUE),

(2,'david','purus.maecenas@hotmail.couk','$2b$12$ytAPDkpgzl2cIhB7x3JMZueHe0QuZJ5vzh4k2cxRoj8CzjTZk6EZa','Admin',
'David','Brown','0217654321','Emma Brown 0218888888',TRUE),

-- Operators
(3,'charlie','a.purus@icloud.couk','$2b$12$5A8IuVK4iZpwylD/fmPu.uwfk4v2zdXGz5TbhE815AvFXnJYDLhV.','Operator',
'Charlie','Wilson','0271234567','Anna Wilson 0277777777',TRUE),

(4,'dana','convallis.est@yahoo.edu','$2b$12$d/kwZXjchp1pfaMlMzJwR.cMpSYof892bBvfVcgk.an/GcXjDMey6','Operator',
'Dana','Taylor','0272345678','Mark Taylor 0276666666',TRUE),

(5,'evan','adipiscing@google.com','$2b$12$UMBkHwLkDVPPRmzKuvP18uEnRLz/ijJJU9XZWQSLwxXjBEnPtka/O','Operator',
'Evan','Johnson','0273456789','Lily Johnson 0275555555',TRUE),

(6,'fiona','ut@outlook.com','$2b$12$leMeyXGjtd7GlPbl7qN/0uMLoHFkrfj9GMjsvGS5L6KkSqV.Is8vy','Operator',
'Fiona','White','0274567890','Tom White 0274444444',TRUE),

(7,'george','rhoncus.proin@protonmail.org','$2b$12$gCYsbmUf03bYxwAOd8ttReqUH4CMs8LJAwW.QFe/8R2S/HTcErBWG','Operator',
'George','Martin','0275678901','Kate Martin 0273333333',TRUE),

(8,'hannah','in.scelerisque@yahoo.edu','$2b$12$w6gv7GlPxYgmm2FtbYcmRud4ZCeZZeFTzyWusnD5yi6kEstZDm2UW','Operator',
'Hannah','Clark','0276789012','Paul Clark 0272222222',TRUE),

(9,'lan','accumsan@outlook.org','$2b$12$gYP8mHAjqQneYBmIcvTLdeFY5DadTrf.601qUNemhT17gGoslnf1a','Operator',
'Lan','Walker','0277890123','Sophie Walker 0271111111',TRUE),

(10,'jane','neque@outlook.couk','$2b$12$RS407/Uz.u3zTS/CB/QdS.yUbCNl3KrkMfvT7bH56nwyl0soyhuPq','Operator',
'Jane','Hall','0278901234','Chris Hall 0270000000',TRUE),

(11,'kyle','congue.a@protonmail.couk','$2b$12$sLaWVc.B8h5DqbGWhhd6E.faMAeSCx8GBB084coN7PZ2m0g7BqgCe','Operator',
'Kyle','Allen','0279012345','Mia Allen 0271010101',TRUE),

(12,'lily','pellentesque@aol.couk','$2b$12$lATA3yljv7wm6b6hWyq2weBB7XXfUBGvZsn6vqEm0R9R550.tMA6y','Operator',
'Lily','Young','0270123456','Noah Young 0272020202',TRUE),

-- Observers
(13,'mike','eget.venenatis.a@yahoo.com','$2b$12$qEIXIkGpckvXhcM7vQz9P.ojg4QqKC49S963L6X4eWKLKLUvVJqdC','Observer',
'Mike','Scott','0221234567','Sarah Scott 0229999999',TRUE),

(14,'nina','posuere.at@protonmail.edu','$2b$12$v.uhDgWylXT74l.L80wiDub30c.gaIMj/kLXmzKcS41oY0mVwaLIO','Observer',
'Nina','Green','0222345678','Peter Green 0228888888',TRUE),

(15,'oscar','fermentum.vel@google.com','$2b$12$zM1q8wSoC3c.jUjSgDGOnuS6oKSnsqJ7DjfYArx4YTWOtyNuYlGWW','Observer',
'Oscar','Adams','0223456789','Grace Adams 0227777777',TRUE),

(16,'paula','fermentum@hotmail.couk','$2b$12$OdlVAexlCn0JfJo0FQmoIelm5/u5zSQxoBScem2SGpgpllcTmJGyi','Observer',
'Paula','Baker','0224567890','John Baker 0226666666',TRUE),

(17,'quinn','et.netus.et@icloud.net','$2b$12$H3yk6.OapbSj0lrmgeQuGuJmlcHDHlkEpCPk4/vUkY/29Qqtz5bTG','Observer',
'Quinn','Nelson','0225678901','Ella Nelson 0225555555',TRUE),

(18,'rita','mauris.eu.turpis@hotmail.net','$2b$12$cKBTEbHOODVldkUqIeujJ.CgJlMbQ6iF4q9miOXSbt/HSJMOBMXEW','Observer',
'Rita','Carter','0226789012','Henry Carter 0224444444',TRUE),

(19,'sam','donec.est@icloud.edu','$2b$12$ENnC9ncacvx/Hn6KS.AqVuX8LXZVuSWpiJF25ojy4nC.fH61/A6gG','Observer',
'Sam','Mitchell','0227890123','Olivia Mitchell 0223333333',TRUE),

(20,'tina','molestie.sed.id@aol.edu','$2b$12$WAsSglp2sQrogJTbTtAeTu4G5gutmm1zIwmvTsi7qrvW669nUx8Fu','Observer',
'Tina','Perez','0228901234','Lucas Perez 0222222222',TRUE),

(21,'uma','ipsum.cursus.vestibulum@outlook.ca','$2b$12$rUL/F8VodxFFdbVZprjN.OGPF27cF1323eCv2Wdtb4kVT792dxey.','Observer',
'Uma','Roberts','0229012345','Jack Roberts 0221111111',TRUE),

(22,'victor','suspendisse.commodo@hotmail.net','$2b$12$/8hi0aAYl/qWE4KpDWpxNe7cYKrWhMAtE8pLy8hCRKlvZ18lnzGFi','Observer',
'Victor','Turner','0220123456','Emily Turner 0220000000',TRUE);

-- 2. Lines

INSERT INTO public.lines (line_id, line_name, line_type, description, active, created_by, created_at, boundary_geojson, track_geojson, center_latitude, center_longitude) VALUES (5, 'Godley Head Walkway', 'Trap', 'Coastal region', true, 2, '2025-01-22 20:21:07.098901', '{"type": "Polygon", "coordinates": [[[172.776082, -43.584183], [172.778957, -43.585334], [172.782862, -43.584277], [172.783978, -43.58695], [172.790029, -43.585986], [172.795694, -43.582505], [172.795179, -43.581355], [172.790244, -43.58409], [172.78651, -43.585085], [172.784708, -43.58524], [172.78445, -43.584121], [172.785394, -43.583282], [172.78239, -43.582878], [172.77827, -43.584028], [172.776082, -43.584183]]]}', '{"type": "LineString", "coordinates": [[172.777525, -43.584494], [172.778737, -43.584743], [172.779638, -43.584494], [172.781376, -43.58423], [172.783501, -43.583904], [172.784026, -43.585], [172.784364, -43.586453], [172.787926, -43.585769], [172.789986, -43.585054], [172.791445, -43.584712], [172.792647, -43.583779], [172.794621, -43.582722]]}', -43.584152, 172.785888);
INSERT INTO public.lines (line_id, line_name, line_type, description, active, created_by, created_at, boundary_geojson, track_geojson, center_latitude, center_longitude) VALUES (1, 'Bottle Lake', 'Trap', 'Dense forest area', true, 1, '2025-01-22 20:21:07.098901', '{"type": "Polygon", "coordinates": [[[172.681346, -43.465691], [172.685552, -43.472294], [172.697654, -43.469366], [172.708468, -43.471608], [172.705722, -43.459336], [172.688212, -43.457841], [172.680745, -43.46214], [172.681346, -43.465691]]]}', '{"type": "LineString", "coordinates": [[172.684779, -43.467996], [172.686549, -43.467513], [172.693545, -43.465628], [172.694467, -43.464398], [172.698094, -43.464196], [172.700518, -43.464382], [172.702664, -43.463495], [172.703029, -43.461345], [172.702793, -43.460255], [172.702686, -43.459679]]}', -43.465067, 172.694607);
INSERT INTO public.lines (line_id, line_name, line_type, description, active, created_by, created_at, boundary_geojson, track_geojson, center_latitude, center_longitude) VALUES (3, 'Bridle Path Walk', 'Trap', 'Hilly terrain', true, 1, '2025-01-22 20:21:07.098901', '{"type": "Polygon", "coordinates": [[[172.706591, -43.584976], [172.707042, -43.588846], [172.705926, -43.589965], [172.704059, -43.590836], [172.703995, -43.591411], [172.705132, -43.591597], [172.706484, -43.591628], [172.706977, -43.590369], [172.707857, -43.589686], [172.708737, -43.58911], [172.707707, -43.586406], [172.707213, -43.585147], [172.706591, -43.584976]]]}', '{"type": "LineString", "coordinates": [[172.707318, -43.586903], [172.707447, -43.58782], [172.70808, -43.588547], [172.708176, -43.589072], [172.707956, -43.589192], [172.707345, -43.589285], [172.707028, -43.589503], [172.706529, -43.590093], [172.70624, -43.590334], [172.705885, -43.590937], [172.705537, -43.591216], [172.704909, -43.591119], [172.704426, -43.591127]]}', -43.588302, 172.706366);
INSERT INTO public.lines (line_id, line_name, line_type, description, active, created_by, created_at, boundary_geojson, track_geojson, center_latitude, center_longitude) VALUES (2, 'Waimakariri River', 'Trap', 'Along river bank', true, 1, '2025-01-22 20:21:07.098901', '{"type": "Polygon", "coordinates": [[[172.633291, -43.421726], [172.635137, -43.422941], [172.637991, -43.421726], [172.644428, -43.419061], [172.646059, -43.417144], [172.645029, -43.416037], [172.636145, -43.419762], [172.633291, -43.421726]]]}', '{"type": "LineString", "coordinates": [[172.63533, -43.422365], [172.635888, -43.422006], [172.635201, -43.42143], [172.637218, -43.42051], [172.641038, -43.418874], [172.643334, -43.418172], [172.644428, -43.417611], [172.644557, -43.416957]]}', -43.419489, 172.639675);
INSERT INTO public.lines (line_id, line_name, line_type, description, active, created_by, created_at, boundary_geojson, track_geojson, center_latitude, center_longitude) VALUES (4, 'Travis Nature Heritage Park', 'Trap', 'Near wetland area', true, 1, '2025-01-22 20:21:07.098901', '{"type": "Polygon", "coordinates": [[[172.69753, -43.484976], [172.697209, -43.486011], [172.696264, -43.487023], [172.695524, -43.487521], [172.695267, -43.487918], [172.696576, -43.488081], [172.697455, -43.487451], [172.69796, -43.48647], [172.698153, -43.48545], [172.69797, -43.484968], [172.69753, -43.484976]]]}', '{"type": "LineString", "coordinates": [[172.697734, -43.485147], [172.697777, -43.485497], [172.697724, -43.485964], [172.697681, -43.486283], [172.697563, -43.486649], [172.697316, -43.486875], [172.69693, -43.486992], [172.69693, -43.487264], [172.69664, -43.487459], [172.696146, -43.487591], [172.695621, -43.487755]]}', -43.486525, 172.696710);

-- 3. Operator_Line
INSERT INTO Operator_Line (user_id, line_id) VALUES
(3,1),(4,1),
(5,2),(6,2),
(7,3),(8,3),
(9,4),(10,4),
(11,5),(12,5);

-- 4. Trap_Type
INSERT INTO Trap_Type (trap_type_id, trap_name, active, created_by) VALUES
(1, 'A24', TRUE, 1),
(2, 'DOC 150', TRUE, 1),
(3, 'DOC 200', TRUE, 1),
(4, 'DOC 250', TRUE, 1),
(5, 'Flipping Timmy', TRUE, 1),
(6, 'Rat trap', TRUE, 1),
(7, 'T-Rex Rat Trap', TRUE, 1),
(8, 'Trapinator', TRUE, 1),
(9, 'Victor', TRUE, 1);

-- 5. Traps


INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (1, 'Travis Nature Heritage Park-001', 2, 4, -43.485334, 172.697745, true, 1, '2025-02-22 20:34:25.493272');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (2, 'Travis Nature Heritage Park-002', 6, 4, -43.485941, 172.697724, true, 1, '2025-02-22 20:34:35.445269');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (3, 'Travis Nature Heritage Park-003', 9, 4, -43.486517, 172.697563, true, 1, '2025-03-22 20:34:42.681897');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (4, 'Travis Nature Heritage Park-004', 1, 4, -43.487202, 172.696930, true, 1, '2025-04-22 20:35:42.877255');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (5, 'Travis Nature Heritage Park-005', 5, 4, -43.487630, 172.695985, true, 1, '2025-05-22 20:35:51.17398');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (6, 'Bottle Lake-001', 1, 1, -43.467684, 172.685273, true, 1, '2025-01-22 20:36:07.050864');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (7, 'Bottle Lake-002', 3, 1, -43.465566, 172.693555, true, 1, '2025-01-23 20:36:14.235201');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (8, 'Bottle Lake-003', 4, 1, -43.464289, 172.699521, true, 1, '2025-01-24 20:36:22.925008');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (9, 'Bottle Lake-004', 8, 1, -43.459741, 172.702653, true, 1, '2025-01-25 20:36:29.762008');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (10, 'Waimakariri River-001', 5, 2, -43.416988, 172.644535, true, 1, '2025-01-22 20:36:45.638236');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (11, 'Waimakariri River-002', 3, 2, -43.418609, 172.641639, true, 1, '2025-01-24 20:36:52.210552');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (12, 'Waimakariri River-003', 7, 2, -43.419450, 172.639750, true, 1, '2025-01-25 20:36:57.63082');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (13, 'Waimakariri River-004', 8, 2, -43.422115, 172.635695, true, 1, '2025-01-26 20:37:05.619956');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (14, 'Godley Head Walkway-001', 4, 5, -43.584588, 172.778871, true, 1, '2025-01-22 20:38:29.662908');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (15, 'Godley Head Walkway-002', 6, 5, -43.583873, 172.783549, true, 1, '2025-02-22 20:38:36.986251');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (16, 'Godley Head Walkway-003', 7, 5, -43.585396, 172.788956, true, 1, '2025-03-22 20:38:47.757332');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (17, 'Godley Head Walkway-004', 8, 5, -43.582754, 172.794621, true, 1, '2025-04-22 20:38:55.904289');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (18, 'Bridle Path Walk-001', 4, 3, -43.587766, 172.707422, true, 1, '2025-01-22 20:56:03.200028');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (19, 'Bridle Path Walk-002', 7, 3, -43.588364, 172.707986, true, 1, '2025-01-23 20:56:11.673094');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (20, 'Bridle Path Walk-003', 7, 3, -43.589173, 172.707771, true, 1, '2025-01-24 20:56:27.198498');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (21, 'Bridle Path Walk-004', 5, 3, -43.589825, 172.706784, true, 1, '2025-01-25 20:56:35.669798');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (22, 'Bridle Path Walk-005', 5, 3, -43.591115, 172.704831, true, 1, '2025-01-26 20:56:41.390324');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (23, 'Bottle Lake-005', 2, 1, -43.460536, 172.702836, true, 1, '2025-03-22 20:57:20.469734');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (24, 'Waimakariri River-005', 4, 2, -43.422318, 172.635394, true, 1, '2025-03-22 20:57:30.602261');
INSERT INTO public.traps (trap_id, trap_code, trap_type_id, line_id, latitude, longitude, active, created_by, created_at) VALUES (25, 'Godley Head Walkway-005', 2, 5, -43.583243, 172.793646, true, 1, '2025-04-23 20:58:03.156043');

-- 6. Species
INSERT INTO Species (species_id, species_name, active, created_by) VALUES
(1, 'Ferret', TRUE, 1),
(2, 'Hedgehog', TRUE, 1),
(3, 'Mouse', TRUE, 1),
(4, 'Possum', TRUE, 1),
(5, 'Kiore Rat', TRUE, 1),
(6, 'Norway Rat', TRUE, 1),
(7, 'Ship Rat', TRUE, 1),
(8, 'Stoat', TRUE, 1),
(9, 'Weasel', TRUE, 1),
(10, 'Unspecified', TRUE, 1),
(11, 'None', TRUE, 1);

-- 7. Status
INSERT INTO Status (status_id, status_name, active, created_by) VALUES
(1, 'Initial set', TRUE, 1),
(2, 'Removed for Repair', TRUE, 1),
(3, 'Sprung', TRUE, 1),
(4, 'Still set, bait OK', TRUE, 1),
(5, 'Still set, bait bad', TRUE, 1),
(6, 'Still set, bait missing', TRUE, 1),
(7, 'Trap Replaced', TRUE, 1),
(8, 'Trap gone', TRUE, 1),
(9, 'Trap interfered with', TRUE, 1);

-- 8. Bait_Type
INSERT INTO Bait_Type (bait_id, bait_name, active, created_by) VALUES
(1, 'Carrot', TRUE, 1),
(2, 'Cereal', TRUE, 1),
(3, 'Cheese', TRUE, 1),
(4, 'Chocolate', TRUE, 2),
(5, 'Dehydrated Rabbit', TRUE, 1),
(6, 'Dried fruit', TRUE, 1),
(7, 'Ferret bedding', TRUE, 1),
(8, 'Fish', TRUE, 1),
(9, 'Fresh Possum', TRUE, 1),
(10, 'Fresh Rabbit', TRUE, 1),
(11, 'Fresh fruit', TRUE, 1),
(12, 'Fresh meat', TRUE, 1),
(13, 'Golf ball', TRUE, 1),
(14, 'Good Nature Chocolate', TRUE, 1),
(15, 'Good Nature Meat Lovers', TRUE, 1),
(16, 'Goodnature Blood', TRUE, 1),
(17, 'Goodnature Cinnamon pre feed', TRUE, 1),
(18, 'Goodnature Nut Butter', TRUE, 1),
(19, 'Lure', TRUE, 1),
(20, 'Lure-it Salmon Spray', TRUE, 1),
(21, 'Mayo', TRUE, 1),
(22, 'Mustelid and Cat Lure', TRUE, 1),
(23, 'NARA Blocks', TRUE, 1),
(24, 'NZAT Lure - Original', TRUE, 1),
(25, 'None', TRUE, 1),
(26, 'Nut', TRUE, 1),
(27, 'Nutella', TRUE, 1),
(28, 'Other (please specify)', TRUE, 1),
(29, 'Peanut butter', TRUE, 1),
(30, 'PoaUku', TRUE, 1),
(31, 'Possum Dough', TRUE, 1),
(32, 'Rabbit oil', TRUE, 1),
(33, 'Rat and Possum Lure', TRUE, 1),
(34, 'Rat oil', TRUE, 1),
(35, 'Salmon', TRUE, 1),
(36, 'Salmon oil', TRUE, 1),
(37, 'Salted Possum', TRUE, 1),
(38, 'Salted Rabbit', TRUE, 1),
(39, 'Salted meat', TRUE, 1),
(40, 'Smooth', TRUE, 1),
(41, 'Terracotta Lures', TRUE, 1),
(42, 'Tinned Sardines', TRUE, 1),
(43, 'Whole egg', TRUE, 1);


-- 9. Trap_Condition
INSERT INTO Trap_Condition (condition_id, condition_name, active, created_by) VALUES
(1, 'OK', TRUE, 1),
(2, 'Needs maintenance', TRUE, 1),
(3, 'Repaired', TRUE, 1),
(4, 'Regassed', TRUE, 1),
(5, 'Recurred', TRUE, 1),
(6, 'Battery charge', TRUE, 1);





-- 10. Trap_Catches
INSERT INTO Trap_Catches
(catch_id, trap_id, date_checked, operator_id, species_id, sex, maturity, status_id, rebaited, bait_id, condition_id, strikes, notes, active)
VALUES
(1, 1, '2025-05-16 08:30', 9, 7, 'Male', 'Adult', 3, TRUE, 29, 1, 1, 'Caught near the stream', TRUE),
(2, 2, '2025-05-18 09:00', 9, 3, 'Female', 'Juvenile', 3, FALSE, 2, 1, 1, 'Trap checked, no issues', TRUE),
(3, 3, '2025-06-13 09:30', 9, 11, NULL, NULL, 4, TRUE, 4, 2, 0, 'Trap sprung, nothing caught', TRUE),
(4, 4, '2026-01-06 10:00', 10, 4, 'Female', 'Adult', 3, FALSE, 8, 2, 1, 'Possum caught', TRUE),
(5, 5, '2026-03-16 10:30', 10, 11, NULL, NULL, 6, FALSE, 25, 3, 0, 'Bait missing, trap still set', TRUE),

(6, 6, '2025-05-21 08:20', 3, 5, 'Male', 'Adult', 3, TRUE, 35, 1, 2, 'Two Kiore rats caught', TRUE),
(7, 7, '2025-05-22 09:05', 3, 11, NULL, NULL, 4, FALSE, 25, 1, 0, 'Still set, no catch', TRUE),
(8, 8, '2025-05-27 09:40', 4, 8, 'Female', 'Adult', 3, TRUE, 21, 2, 1, 'Stoat captured', TRUE),
(9, 9, '2026-01-17 10:10', 4, 11, NULL, NULL, 5, FALSE, 25, 2, 0, 'Bait bad', TRUE),
(10, 23, '2026-02-27 10:45', 3, 6, 'Male', 'Adult', 3, TRUE, 33, 1, 1, 'Norway rat caught', TRUE),

(11, 11, '2025-05-11 08:15', 5, 3, 'Male', 'Juvenile', 3, FALSE, 29, 1, 1, 'Small mouse caught', TRUE),
(12, 12, '2025-06-01 08:50', 5, 11, NULL, NULL, 2, FALSE, 25, 2, 0, 'Removed for repair', TRUE),
(13, 13, '2025-08-28 09:25', 6, 9, 'Female', 'Adult', 3, TRUE, 8, 1, 1, 'Weasel caught', TRUE),
(14, 10, '2026-01-18 10:00', 6, 11, NULL, NULL, 4, FALSE, 25, 1, 0, 'Still set, bait OK', TRUE),
(15, 24, '2026-02-08 10:35', 5, 2, 'Male', 'Juvenile', 3, FALSE, 1, 2, 1, 'Hedgehog captured', TRUE),

(16, 16, '2025-05-21 08:10', 11, 7, 'Male', 'Adult', 3, TRUE, 29, 1, 1, 'Ship rat in wetland edge', TRUE),
(17, 17, '2025-06-13 08:45', 11, 11, NULL, NULL, 8, FALSE, 25, 4, 0, 'Trap gone', TRUE),
(18, 14, '2025-09-16 09:30', 12, 4, 'Female', 'Adult', 3, TRUE, 12, 2, 1, 'Possum captured', TRUE),
(19, 15, '2026-01-29 10:00', 12, 11, NULL, NULL, 9, FALSE, 25, 5, 0, 'Trap interfered with', TRUE),
(20, 25, '2026-02-19 10:30', 11, 1, 'Male', 'Adult', 3, FALSE, 7, 1, 1, 'Ferret caught', TRUE),

(21, 21, '2025-05-26 08:20', 7, 6, 'Female', 'Adult', 3, TRUE, 35, 1, 1, 'Norway rat caught', TRUE),
(22, 22, '2025-07-15 09:00', 7, 11, NULL, NULL, 7, FALSE, 25, 3, 0, 'Trap replaced', TRUE),
(23, 20, '2025-11-13 09:40', 8, 8, 'Male', 'Adult', 3, TRUE, 19, 1, 1, 'Stoat caught near dune', TRUE),
(24, 18, '2026-01-22 10:15', 8, 11, NULL, NULL, 4, FALSE, 25, 1, 0, 'Still set, bait OK', TRUE),
(25, 19, '2026-03-20 10:50', 7, 4, 'Female', 'Adult', 3, TRUE, 9, 2, 1, 'Possum caught on coastal line', TRUE);



-- 12. Observation_Type
INSERT INTO Observation_Type
(observation_id, observation_name, active, created_by, created_at)
VALUES
(1, 'bird sightings', TRUE, 1, '2025-01-16 11:00'),
(2, 'predator tracks', TRUE, 1, '2025-01-16 11:00'),
(3, 'predator sightings', TRUE, 1, '2025-01-16 11:00'),
(4, 'native species tracks ', TRUE, 1, '2025-01-16 11:00'),
(5, 'native species sightings', TRUE, 2, '2025-01-17 11:00'),
(6, 'other', TRUE, 2, '2025-01-17 11:00');



-- 11. Incidental_Sightings
INSERT INTO Incidental_Sightings
(sighting_id, date_observed, operator_id, observation_id, species_id, line_id, latitude, longitude, count, notes, active)
VALUES
(1, '2025-12-16 11:00', 3, 2, 8, 1, -43.6410, 172.4710, 1, 'Observed stoat tracks near trap F003', TRUE),
(2, '2026-01-17 11:20', 5, 3, 4, 2, -43.6512, 172.4815, 1, 'Possum seen in nearby tree', TRUE),
(3, '2026-02-12 11:45', 7, 3, 3, 3, -43.6615, 172.4911, 2, 'Two mice seen along line', TRUE),
(4, '2026-02-15 11:10', 9, 3, 1, 4, -43.6710, 172.5018, 1, 'Ferret sighted crossing wetland track', TRUE),
(5, '2026-03-19 11:30', 11, 3, 7, 5, -43.6814, 172.5110, 1, 'Ship rat seen near coastal scrub', TRUE);






SELECT setval(
    pg_get_serial_sequence('Users', 'user_id'),
    COALESCE((SELECT MAX(user_id) FROM Users), 1),
    true
);

SELECT setval(
    pg_get_serial_sequence('Lines', 'line_id'),
    COALESCE((SELECT MAX(line_id) FROM Lines), 1),
    true
);

SELECT setval(
    pg_get_serial_sequence('Traps', 'trap_id'),
    COALESCE((SELECT MAX(trap_id) FROM Traps), 1),
    true
);

SELECT setval(
    pg_get_serial_sequence('Trap_Catches', 'catch_id'),
    COALESCE((SELECT MAX(catch_id) FROM Trap_Catches), 1),
    true
);

SELECT setval(
    pg_get_serial_sequence('Incidental_Sightings', 'sighting_id'),
    COALESCE((SELECT MAX(sighting_id) FROM Incidental_Sightings), 1),
    true
);

SELECT setval(
    pg_get_serial_sequence('Species', 'species_id'),
    COALESCE((SELECT MAX(species_id) FROM Species), 1),
    true
);

SELECT setval(
    pg_get_serial_sequence('Observation_Type', 'observation_id'),
    COALESCE((SELECT MAX(observation_id) FROM Observation_Type), 1),
    true
);

