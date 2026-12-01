import { Route } from "react-router";
import { Col, Row } from "reactstrap";
import AdminWelcome from "../components/admin/admin-welcome";
import DoctorLogin from "../components/doctor/doctorLogin";
import LoginCard from "../components/LoginCard";
import LoginNav from "../components/LoginNav";
import PatientLogin from "../components/patient/loginPatient";
import doctor_login from "../assets/doctor_2.jpg";
import SignUp from "../components/patient/signUp";
export default function EntryRoutes() {
	return (
		<>
			<Route path="/adminLogin">
				<AdminWelcome />
			</Route>
			<Route path="/doctorLogin">
				<DoctorLogin />
			</Route>
			<Route path="/patientLogin">
				<PatientLogin />
			</Route>
			<Route path="/signUp">
				<LoginNav msg="signup" />
				<Row mt="7">
					<LoginCard
						src={doctor_login}
						msg="Welcome to Global Hospitals"
					/>
					<Col>
						<h1>Sign Up</h1>
						<SignUp />
					</Col>
				</Row>
			</Route>
		</>
	);
}
