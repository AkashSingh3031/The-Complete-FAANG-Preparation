import { Route, Switch } from "react-router";
import GetDoctor from "../components/doctor/getDoctor";
import BookAppointment from "../components/patient/bookAppointment";
import GetPatientProfile from "../components/patient/getPatientProfile";
import PatientAppointments from "../components/patient/patientAppointments";
import Cookies from "js-cookie";
export default function PatientRoutes() {
	return (
		<Switch>
			<Route exact path="/patientLogin">
				<GetDoctor msg="patient" />
			</Route>
			<Route exact path="/patientLogin/bookAppointment">
				<BookAppointment />
			</Route>
			<Route exact path="/patientLogin/getPatientProfile">
				<GetPatientProfile patient_id={Cookies.get("patient_id")} />
			</Route>
			<Route exact path="/patientLogin/patientAppointments">
				<PatientAppointments />
			</Route>
		</Switch>
	);
}
