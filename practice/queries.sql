select * from patients order by name;
select * from patients where language = 'Portuguese';
select * from patients join appointments a on patients.id = a.patient_id;
select count(id) from appointments group by doctor;
select * from patients p join appointments a on p.id = a.patient_id where p.name like 'A%' and a.starts_at > '2027-01-05';
select * from patients p join appointments a on p.id = a.patient_id;
-- update John appointment to 10:00
update appointments
set starts_at = '2027-01-05 10:00:00'
where patient_id = (select id from patients where name = 'John Smith');
-- delete Maria's appointment
delete from appointments
where patient_id = (select id from patients where name = 'Maria Lima');