import CreateBicycleForm from "../components/CreateBicycleForm";

function CreateBicyclePage({ onCreated }) {
  return (
    <div className="max-w-2xl">
      <CreateBicycleForm onCreated={onCreated} />
    </div>
  );
}

export default CreateBicyclePage;
