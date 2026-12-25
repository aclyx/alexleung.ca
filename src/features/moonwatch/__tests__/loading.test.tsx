import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";

import { Moonwatch } from "../Moonwatch";
import { mount } from "../viewer";

jest.mock("../viewer", () => ({
  mount: jest.fn(() => ({ draw: jest.fn(), destroy: jest.fn() })),
}));

test("shows download progress, resets on retry and keeps the preview until the first frame", async () => {
  render(<Moonwatch />);
  await waitFor(() => expect(mount).toHaveBeenCalledTimes(1));
  const events = jest.mocked(mount).mock.calls[0][1];
  const download = () =>
    screen.getByRole("progressbar", { name: "Movement download" });
  expect(download()).not.toHaveAttribute("aria-valuenow");
  act(() => events.progress(64));
  expect(download()).toHaveAttribute("aria-valuenow", "64");
  expect(screen.getByRole("status")).toHaveTextContent(
    "Loading the movement… 64%"
  );

  act(() => events.failure());
  expect(screen.queryByRole("progressbar")).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  await waitFor(() => expect(mount).toHaveBeenCalledTimes(2));
  const retry = jest.mocked(mount).mock.calls[1][1];
  expect(download()).not.toHaveAttribute("aria-valuenow");

  act(() => retry.progress(100));
  expect(screen.getByRole("status")).toHaveTextContent(
    "Preparing the movement…"
  );
  const preview = screen.getByRole("img", { name: /reverse panda dial/ });
  expect(preview).toBeVisible();
  act(() => retry.ready());
  expect(preview).not.toBeInTheDocument();
  expect(screen.queryByRole("progressbar")).not.toBeInTheDocument();
});
